#!/usr/bin/env python3
"""
Moast video schema audit.

Audits VideoObject structured data on Shopify (or any) product pages.
Standard library only. Outputs JSON findings for Claude to turn into a report.

Usage:
  python3 audit.py https://store.com/products/handle [more URLs...]
  python3 audit.py --html saved_page.html --url https://store.com/products/handle
  python3 audit.py URL --sitemap        # also check the store's sitemap for video entries

Exit code is 0 even when checks fail; failures are reported in the JSON.
"""

import argparse
import json
import re
import sys
import urllib.error
import urllib.parse
import urllib.request
from html.parser import HTMLParser

UA = ("Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 "
      "(KHTML, like Gecko) Chrome/131.0 Safari/537.36 MoastVideoSchemaAudit/1.0")
TIMEOUT = 20

VIDEO_FILE_RE = re.compile(r"\.(mp4|m3u8|webm|mov|m4v|ogv)(\?|$)", re.I)
ISO_DATETIME_RE = re.compile(
    r"^\d{4}-\d{2}-\d{2}(T\d{2}:\d{2}(:\d{2}(\.\d+)?)?(Z|[+-]\d{2}:?\d{2})?)?$")
ISO_TZ_RE = re.compile(r"(Z|[+-]\d{2}:?\d{2})$")
ISO_DURATION_RE = re.compile(
    r"^P(?!$)(\d+Y)?(\d+M)?(\d+W)?(\d+D)?(T(?=\d)(\d+H)?(\d+M)?(\d+(\.\d+)?S)?)?$")

# Third-party video / shoppable video apps whose scripts we can recognize.
# Detection is informational only: these usually render videos with JavaScript,
# so videos they show may not appear in raw HTML.
SHOPPABLE_VIDEO_APPS = {
    "Moast": ["moast.io"],
    "Tolstoy": ["gotolstoy.com"],
    "Videowise": ["videowise.com"],
    "Firework": ["fireworkapi.com", "fw.tv", "fwcdn"],
    "Whatmore": ["whatmore.ai", "whatmore.live"],
    "Vimotia": ["vimotia.com"],
    "ReelUp": ["reelup.io"],
    "Vidjet": ["vidjet.io"],
    "Wyzowl": ["wyzowl.com"],
    "Shoppable video by Videoly": ["videoly.co"],
}
REVIEW_APPS_WITH_VIDEO = {
    "Okendo": ["okendo.io"],
    "Yotpo": ["yotpo.com"],
    "Loox": ["loox.io"],
    "Judge.me": ["judge.me"],
    "Junip": ["junip.co"],
}


def fetch(url, accept="text/html,application/xhtml+xml,*/*"):
    req = urllib.request.Request(url, headers={"User-Agent": UA, "Accept": accept})
    with urllib.request.urlopen(req, timeout=TIMEOUT) as r:
        charset = r.headers.get_content_charset() or "utf-8"
        return r.geturl(), r.status, r.read().decode(charset, errors="replace")


class PageParser(HTMLParser):
    """Collects JSON-LD blocks, microdata VideoObjects, video tags, iframes, scripts."""

    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.jsonld_raw = []
        self._in_jsonld = False
        self._buf = []
        self.video_tags = []      # {"src":..., "poster":..., "sources":[...]}
        self._cur_video = None
        self.iframes = []
        self.script_srcs = []
        self.inline_script_snippets = []
        self._in_script = False
        self.microdata_video = 0
        self.og_video = []
        self.caption_tracks = 0
        self.title = ""
        self._in_title = False
        self.canonical = None

    def handle_starttag(self, tag, attrs):
        a = {k.lower(): (v or "") for k, v in attrs}
        if tag == "script":
            t = a.get("type", "").lower()
            if "ld+json" in t:
                self._in_jsonld = True
                self._buf = []
            else:
                self._in_script = True
                self._buf = []
            if a.get("src"):
                self.script_srcs.append(a["src"])
        elif tag == "video":
            self._cur_video = {"src": a.get("src", ""), "poster": a.get("poster", ""),
                               "sources": [], "data_src": a.get("data-src", "")}
            self.video_tags.append(self._cur_video)
        elif tag == "track" and a.get("kind", "").lower() in ("captions", "subtitles"):
            self.caption_tracks += 1
        elif tag == "source" and self._cur_video is not None:
            s = a.get("src") or a.get("data-src")
            if s:
                self._cur_video["sources"].append(s)
        elif tag == "iframe":
            src = a.get("src") or a.get("data-src") or ""
            if src:
                self.iframes.append(src)
        elif tag == "meta":
            prop = (a.get("property") or a.get("name") or "").lower()
            if prop in ("og:video", "og:video:url", "og:video:secure_url") and a.get("content"):
                self.og_video.append(a["content"])
        elif tag == "link" and a.get("rel", "").lower() == "canonical":
            self.canonical = a.get("href")
        elif tag == "title":
            self._in_title = True
        it = a.get("itemtype", "")
        if "schema.org/VideoObject" in it:
            self.microdata_video += 1

    def handle_endtag(self, tag):
        if tag == "script":
            if self._in_jsonld:
                self.jsonld_raw.append("".join(self._buf))
            elif self._in_script:
                txt = "".join(self._buf)
                if txt.strip():
                    self.inline_script_snippets.append(txt[:20000])
            self._in_jsonld = False
            self._in_script = False
            self._buf = []
        elif tag == "video":
            self._cur_video = None
        elif tag == "title":
            self._in_title = False

    def handle_data(self, data):
        if self._in_jsonld or self._in_script:
            self._buf.append(data)
        elif self._in_title:
            self.title += data


def parse_jsonld(raw_blocks):
    items, errors = [], []
    for i, raw in enumerate(raw_blocks):
        txt = raw.strip()
        if not txt:
            continue
        try:
            data = json.loads(txt)
        except json.JSONDecodeError as e:
            # Common Shopify theme bug: trailing commas or Liquid leftovers.
            cleaned = re.sub(r",\s*([}\]])", r"\1", txt)
            try:
                data = json.loads(cleaned)
                errors.append({"block": i, "error": f"Invalid JSON (trailing comma): {e.msg}",
                               "recoverable": True})
            except json.JSONDecodeError:
                errors.append({"block": i, "error": f"Invalid JSON: {e.msg} at char {e.pos}",
                               "recoverable": False, "snippet": txt[max(0, e.pos - 80):e.pos + 80]})
                continue
        items.append(data)
    return items, errors


def types_of(node):
    t = node.get("@type", [])
    return [t] if isinstance(t, str) else list(t or [])


def walk(node, path="$", parent_types=()):
    """Yield (node, path, parent_types) for every dict in a JSON-LD tree."""
    if isinstance(node, dict):
        yield node, path, parent_types
        my_types = tuple(types_of(node))
        for k, v in node.items():
            yield from walk(v, f"{path}.{k}", parent_types + my_types)
    elif isinstance(node, list):
        for i, v in enumerate(node):
            yield from walk(v, f"{path}[{i}]", parent_types)


def as_list(v):
    if v is None:
        return []
    return v if isinstance(v, list) else [v]


def url_of(v):
    """thumbnailUrl may be a string, list, or ImageObject."""
    out = []
    for x in as_list(v):
        if isinstance(x, str):
            out.append(x)
        elif isinstance(x, dict):
            u = x.get("url") or x.get("contentUrl") or x.get("@id")
            if u:
                out.append(u)
    return out


def norm_url(u, base):
    if not u:
        return ""
    u = u.strip()
    if u.startswith("//"):
        u = "https:" + u
    return urllib.parse.urljoin(base, u)


def url_key(u):
    """Loose key for matching the same video across schema and page."""
    p = urllib.parse.urlparse(u)
    path = p.path.rstrip("/")
    yt = re.search(r"(?:youtube\.com/(?:embed/|watch\?v=|shorts/)|youtu\.be/)([\w-]{11})", u)
    if yt:
        return "yt:" + yt.group(1)
    vm = re.search(r"vimeo\.com/(?:video/)?(\d+)", u)
    if vm:
        return "vimeo:" + vm.group(1)
    # Shopify video files: /videos/c/vp/<id>/<id>.HD-1080p.mp4 -> use the id folder
    sv = re.search(r"/videos/c/(?:vp|o)/(?:v/)?([0-9a-f]{32})", path)
    if sv:
        return "shopify:" + sv.group(1)
    return (p.netloc + path).lower()


def check_video_object(vo, base_url):
    """Return list of check results for one VideoObject node."""
    res = []

    def add(check, status, detail, severity):
        res.append({"check": check, "status": status, "detail": detail, "severity": severity})

    name = vo.get("name")
    add("name", "pass" if isinstance(name, str) and name.strip() else "fail",
        name if name else "Missing (required by Google)", "required")

    thumbs = url_of(vo.get("thumbnailUrl")) or url_of(vo.get("thumbnail"))
    if not thumbs:
        add("thumbnailUrl", "fail", "Missing (required by Google)", "required")
    else:
        bad = [t for t in thumbs if not re.match(r"^(https?:)?//", t.strip())]
        add("thumbnailUrl", "warn" if bad else "pass",
            f"Relative URL(s), use absolute: {bad}" if bad else thumbs[0], "required")

    up = vo.get("uploadDate")
    if not up:
        add("uploadDate", "fail", "Missing (required by Google)", "required")
    elif not isinstance(up, str) or not ISO_DATETIME_RE.match(up.strip()):
        add("uploadDate", "fail", f"Not ISO 8601: {up!r}", "required")
    elif "T" not in up or not ISO_TZ_RE.search(up.strip()):
        add("uploadDate", "warn", f"{up} has no time + timezone; Google recommends both", "required")
    else:
        add("uploadDate", "pass", up, "required")

    desc = vo.get("description")
    add("description", "pass" if isinstance(desc, str) and desc.strip() else "warn",
        (desc[:120] + "...") if isinstance(desc, str) and len(desc) > 120 else (desc or "Missing"),
        "recommended")

    cu = vo.get("contentUrl")
    eu = vo.get("embedUrl")
    if not cu and not eu:
        add("contentUrl/embedUrl", "fail",
            "Neither present. Google needs one to fetch the video file; contentUrl preferred",
            "recommended")
    else:
        if cu:
            cu_abs = norm_url(str(cu), base_url)
            page_like = urllib.parse.urlparse(cu_abs).path.rstrip("/") == \
                urllib.parse.urlparse(base_url).path.rstrip("/")
            if page_like:
                add("contentUrl", "fail", f"Points to the page itself ({cu}); must be the video file",
                    "recommended")
            elif re.search(r"\.(mov|avi|wmv|mkv)(\?|$)", cu_abs, re.I):
                add("contentUrl", "warn", f"Points to an original upload ({cu_abs.rsplit('/', 1)[-1][:60]}). "
                    "Use the MP4 copy Shopify creates (much smaller, plays everywhere)", "recommended")
            elif VIDEO_FILE_RE.search(cu_abs) or "youtube" in cu_abs or "vimeo" in cu_abs:
                add("contentUrl", "pass", cu_abs, "recommended")
            else:
                add("contentUrl", "warn", f"Does not look like a video file: {cu_abs}", "recommended")
        elif re.search(r"youtube\.com|youtu\.be|vimeo\.com", str(eu), re.I):
            add("contentUrl", "pass", "Not needed: YouTube/Vimeo embeds have no public file URL; "
                "embedUrl is correct here", "recommended")
        else:
            add("contentUrl", "warn", "Missing; embedUrl present. contentUrl is Google's preferred way "
                "to fetch the file", "recommended")
        if eu:
            add("embedUrl", "pass", eu, "recommended")

    dur = vo.get("duration")
    if not dur:
        add("duration", "warn", "Missing", "recommended")
    elif not isinstance(dur, str) or not ISO_DURATION_RE.match(dur.strip()):
        add("duration", "fail", f"Not ISO 8601 duration (e.g. PT1M30S): {dur!r}", "recommended")
    else:
        add("duration", "pass", dur, "recommended")

    stat = vo.get("interactionStatistic")
    add("interactionStatistic", "pass" if stat else "info",
        "Present" if stat else "Missing (optional; view count signal)", "optional")

    creator = vo.get("creator") or vo.get("author")
    add("creator", "pass" if creator else "info",
        "Present" if creator else "Missing (optional; helps attribution in AI answers)", "optional")
    return res


def shopify_product_media(page_url):
    """For /products/<handle> URLs, read Shopify's public product JSON for video media."""
    p = urllib.parse.urlparse(page_url)
    m = re.search(r"/products/([^/?#]+)", p.path)
    if not m:
        return None
    js_url = f"{p.scheme}://{p.netloc}{p.path.split('/products/')[0]}/products/{m.group(1)}.js"
    try:
        _, status, body = fetch(js_url, accept="application/json")
        data = json.loads(body)
    except Exception as e:  # noqa: BLE001
        return {"available": False, "error": str(e)[:200]}
    media = data.get("media") or []
    vids = []
    for idx, md in enumerate(media):
        mt = md.get("media_type")
        if mt == "video":
            srcs = [s.get("url") for s in md.get("sources", []) if s.get("url")]
            vids.append({"position": idx + 1, "type": "shopify_video", "sources": srcs[:3],
                         "duration_ms": md.get("duration"),
                         "preview_image": (md.get("preview_image") or {}).get("src"),
                         "alt": md.get("alt")})
        elif mt == "external_video":
            vids.append({"position": idx + 1, "type": "external_video",
                         "host": md.get("host"), "external_id": md.get("external_id"),
                         "preview_image": (md.get("preview_image") or {}).get("src"),
                         "alt": md.get("alt")})
    return {"available": True, "title": data.get("title"),
            "published_at": data.get("published_at"),
            "media_count": len(media), "videos": vids}


def detect_apps(html, catalog):
    """Match known app domains anywhere in the HTML (script src, pixels, CSS)."""
    hay = html.lower()
    return [app for app, domains in catalog.items() if any(d in hay for d in domains)]


def audit_page(url, html=None):
    out = {"url": url, "fetched": False}
    try:
        if html is None:
            final_url, status, html = fetch(url)
            out.update({"final_url": final_url, "http_status": status})
            if "/products/" in url and "/products/" not in final_url:
                out["redirect_warning"] = ("Product URL redirected to a non-product page "
                                           "(product may be unpublished or region-locked)")
        else:
            final_url = url
        out["fetched"] = True
    except urllib.error.HTTPError as e:
        out["error"] = f"HTTP {e.code} fetching page"
        return out
    except Exception as e:  # noqa: BLE001
        out["error"] = f"Could not fetch page: {e}"
        return out

    base = final_url
    pp = PageParser()
    try:
        pp.feed(html)
    except Exception as e:  # noqa: BLE001
        out["parse_warning"] = str(e)[:200]

    out["page_title"] = pp.title.strip()[:150]
    out["is_shopify"] = ("cdn.shopify.com" in html) or ("Shopify.theme" in html)

    items, errors = parse_jsonld(pp.jsonld_raw)
    out["jsonld_blocks"] = len(pp.jsonld_raw)
    out["jsonld_errors"] = errors

    # Collect typed nodes
    all_types = []
    video_objects, products = [], []
    for item in items:
        for node, path, parents in walk(item):
            ts = types_of(node)
            all_types.extend(ts)
            if "VideoObject" in ts:
                video_objects.append((node, path, parents))
            if "Product" in ts or "ProductGroup" in ts:
                products.append((node, path))
    out["schema_types_found"] = sorted(set(all_types))
    out["product_schema_count"] = len(products)
    out["microdata_videoobject_count"] = pp.microdata_video

    # Videos visible in raw HTML
    page_videos = []
    for v in pp.video_tags:
        srcs = [s for s in [v["src"], v["data_src"]] + v["sources"] if s]
        if srcs or v["poster"]:
            page_videos.append({"type": "video_tag", "src": norm_url(srcs[0], base) if srcs else "",
                                "poster": norm_url(v["poster"], base)})
    for f in pp.iframes:
        if re.search(r"youtube|youtu\.be|vimeo|wistia|loom|vidyard", f, re.I):
            page_videos.append({"type": "iframe", "src": norm_url(f, base)})
    # Dedupe
    seen, deduped = set(), []
    for v in page_videos:
        k = url_key(v["src"]) if v["src"] else v.get("poster")
        if k and k not in seen:
            seen.add(k)
            deduped.append(v)
    out["videos_in_html"] = deduped

    shop = shopify_product_media(base) if out["is_shopify"] or "/products/" in base else None
    out["shopify_product_media"] = shop
    out["shoppable_video_apps_detected"] = detect_apps(html, SHOPPABLE_VIDEO_APPS)
    out["review_apps_detected"] = detect_apps(html, REVIEW_APPS_WITH_VIDEO)

    # Per-VideoObject checks
    vo_reports, schema_keys = [], set()
    for node, path, parents in video_objects:
        checks = check_video_object(node, base)
        linked = any(t in ("Product", "ProductGroup") for t in parents)
        for k in ("contentUrl", "embedUrl"):
            if node.get(k):
                schema_keys.add(url_key(norm_url(str(node[k]), base)))
        vo_reports.append({"path": path, "name": node.get("name"),
                           "nested_in_product": linked, "checks": checks})
    out["video_objects"] = vo_reports

    # Product -> video linkage. Schema can be split across blocks that share an @id
    # (e.g. the theme's Product plus an app's block {"@id": "...#product", "subjectOf": [...]}),
    # so treat every node carrying a Product's @id as part of that Product.
    all_nodes = []
    for item in items:
        for node, _, _ in walk(item):
            all_nodes.append(node)
    product_ids = {pn.get("@id") for pn, _ in products if pn.get("@id")}
    product_like = [pn for pn, _ in products] + [n for n in all_nodes
                    if n.get("@id") in product_ids and not types_of(n)]
    page_urls = {base.split("#")[0].split("?")[0].rstrip("/")}
    for pn in product_like:
        for u in as_list(pn.get("url")) + as_list(pn.get("@id")):
            if isinstance(u, str):
                page_urls.add(norm_url(u, base).split("#")[0].split("?")[0].rstrip("/"))
    vo_by_id = {}
    for n, _, _ in video_objects:
        if n.get("@id"):
            vo_by_id.setdefault(n["@id"], []).append(n)
    strong, weak = set(), set()
    for pn in product_like:
        for key in ("subjectOf", "video", "hasPart"):
            for ref in as_list(pn.get(key)):
                if isinstance(ref, dict):
                    if "VideoObject" in types_of(ref):
                        strong.add(id(ref))
                    for v in vo_by_id.get(ref.get("@id"), []):
                        strong.add(id(v))
                elif isinstance(ref, str):
                    for v in vo_by_id.get(ref, []):
                        strong.add(id(v))
    for n, _, parents in video_objects:
        if any(t in ("Product", "ProductGroup") for t in parents):
            strong.add(id(n))
        for ref in as_list(n.get("about")):
            if isinstance(ref, dict) and ("Product" in types_of(ref) or ref.get("@id")):
                strong.add(id(n))
            elif isinstance(ref, str):
                key = norm_url(ref, base).split("#")[0].split("?")[0].rstrip("/")
                if ref in product_ids:
                    strong.add(id(n))
                elif key in page_urls or "/products/" in key:
                    weak.add(id(n))
    weak -= strong
    for (n, _, _), rep in zip(video_objects, vo_reports):
        rep["product_link"] = "linked" if id(n) in strong else "plain_url_only" if id(n) in weak else "none"
    n_strong = sum(1 for r in vo_reports if r["product_link"] == "linked")
    n_weak = sum(1 for r in vo_reports if r["product_link"] == "plain_url_only")
    out["video_product_links"] = {"linked": n_strong, "plain_url_only": n_weak,
                                  "not_linked": len(vo_reports) - n_strong - n_weak}
    out["video_linked_to_product"] = bool(vo_reports) and n_strong == len(vo_reports)

    # Coverage: videos on page or in product media that have no matching VideoObject
    detected = []
    for v in deduped:
        if v["src"]:
            detected.append(("html", v["src"], url_key(v["src"])))
    if shop and shop.get("available"):
        for v in shop["videos"]:
            if v["type"] == "shopify_video" and v["sources"]:
                detected.append(("product_media", v["sources"][0], url_key(norm_url(v["sources"][0], base))))
            elif v["type"] == "external_video":
                host, eid = (v.get("host") or "").lower(), v.get("external_id")
                key = f"yt:{eid}" if "youtube" in host else f"vimeo:{eid}" if "vimeo" in host else str(eid)
                detected.append(("product_media", f"{host}:{eid}", key))
    uniq = {}
    for src_type, src, key in detected:
        uniq.setdefault(key, (src_type, src))
    uncovered = [{"source": t, "video": s} for k, (t, s) in uniq.items() if k not in schema_keys]
    out["videos_detected_total"] = len(uniq)
    out["videos_without_schema"] = uncovered

    # Prominence hint for product pages
    if shop and shop.get("available") and shop["videos"]:
        first = min(v["position"] for v in shop["videos"])
        out["first_video_media_position"] = first

    # Videos AI tools can read as text: a transcript in the schema, or a caption track
    n_transcripts = sum(1 for n, _, _ in video_objects
                        if (isinstance(n.get("transcript"), str) and n["transcript"].strip()) or
                        (n.get("transcript") and not isinstance(n.get("transcript"), str)))
    out["caption_tracks"] = pp.caption_tracks
    out["videos_with_text"] = min(out.get("videos_detected_total", 0) or len(video_objects),
                                  n_transcripts + pp.caption_tracks)

    out["summary"] = summarize(out)
    return out


def summarize(r):
    req_fail = rec_issue = 0
    for vo in r.get("video_objects", []):
        for c in vo["checks"]:
            if c["severity"] == "required" and c["status"] != "pass":
                req_fail += 1
            if c["severity"] == "recommended" and c["status"] in ("fail", "warn"):
                rec_issue += 1
    n_vo = len(r.get("video_objects", []))
    n_vid = r.get("videos_detected_total", 0)
    n_unc = len(r.get("videos_without_schema", []))
    js_only = bool(r.get("shoppable_video_apps_detected")) and n_vid == 0

    if n_vid == 0 and n_vo == 0:
        verdict = "no_video_detected_in_html" if not js_only else "videos_likely_js_rendered_no_schema"
    elif n_vo == 0:
        verdict = "videos_without_any_schema"
    elif req_fail:
        verdict = "schema_present_but_invalid"
    elif n_unc:
        verdict = "partial_coverage"
    elif rec_issue or not r.get("video_linked_to_product"):
        verdict = "valid_with_improvements"
    else:
        verdict = "strong"

    # Simple 0-100 score
    score = 0
    if n_vo:
        score += 40
        score -= min(40, req_fail * 10)
        score += 20 if n_vid == 0 or n_unc == 0 else int(20 * (1 - n_unc / max(n_vid, 1)))
        score += max(0, 20 - rec_issue * 4)
        links = r.get("video_product_links") or {}
        if n_vo:
            score += round(10 * (links.get("linked", 0) + 0.5 * links.get("plain_url_only", 0)) / n_vo)
        score += 10 if not r.get("jsonld_errors") else 0
    score = max(0, min(100, score))
    return {"verdict": verdict, "score": score, "video_objects": n_vo,
            "videos_detected": n_vid, "videos_without_schema": n_unc,
            "required_issues": req_fail, "recommended_issues": rec_issue,
            "jsonld_errors": len(r.get("jsonld_errors", []))}


AI_BOTS = {"GPTBot": "ChatGPT", "OAI-SearchBot": "ChatGPT", "ChatGPT-User": "ChatGPT",
           "ClaudeBot": "Claude", "Claude-SearchBot": "Claude", "PerplexityBot": "Perplexity",
           "Google-Extended": "Gemini"}


def robots_blocked_bots(text, path="/products/example-product"):
    """AI crawlers blocked from a product path, per RFC 9309 (own group else *, longest match, Allow wins ties)."""
    groups, cur, last_agent = [], None, False
    for raw in text.splitlines():
        line = raw.split("#", 1)[0].strip()
        m = re.match(r"^([A-Za-z-]+)\s*:\s*(.*)$", line)
        if not m:
            continue
        key, val = m.group(1).lower(), m.group(2).strip()
        if key == "user-agent":
            if cur is None or not last_agent:
                cur = {"agents": [], "rules": []}
                groups.append(cur)
            cur["agents"].append(val.lower())
            last_agent = True
        elif key in ("allow", "disallow") and cur is not None:
            if val:
                cur["rules"].append((key == "allow", val))
            last_agent = False
        else:
            last_agent = False

    def matches(pattern):
        rx = "^" + re.escape(pattern).replace(r"\*", ".*")
        if rx.endswith(r"\$"):
            rx = rx[:-2] + "$"
        return re.match(rx, path) is not None

    blocked = []
    for bot in AI_BOTS:
        mine = [g for g in groups if bot.lower() in g["agents"]] or [g for g in groups if "*" in g["agents"]]
        best = None
        for g in mine:
            for allow, pat in g["rules"]:
                if matches(pat) and (best is None or len(pat) > best[1] or (len(pat) == best[1] and allow)):
                    best = (allow, len(pat))
        if best and not best[0]:
            blocked.append(bot)
    return blocked


def check_ai_access(url):
    p = urllib.parse.urlparse(url)
    root = f"{p.scheme}://{p.netloc}"
    res = {}
    try:
        _, _, body = fetch(root + "/robots.txt", accept="text/plain")
        if body.lstrip().startswith("<"):
            raise ValueError("robots.txt returned HTML")
        blocked = robots_blocked_bots(body)
        res["robots_checked"] = True
        res["blocked_ai_crawlers"] = [{"crawler": b, "serves": AI_BOTS[b]} for b in blocked]
    except Exception as e:  # noqa: BLE001
        res["robots_checked"] = False
        res["robots_error"] = str(e)[:160]
    try:
        req = urllib.request.Request(root + "/llms.txt", headers={"User-Agent": UA, "Accept": "text/plain"})
        with urllib.request.urlopen(req, timeout=TIMEOUT) as r:
            ctype = r.headers.get("Content-Type", "")
            body = r.read(2000).decode("utf-8", "replace")
        res["llms_txt"] = bool(body.strip()) and "html" not in ctype.lower() and not body.lstrip().startswith("<")
    except urllib.error.HTTPError as e:
        res["llms_txt"] = False if e.code == 404 else None
    except Exception:  # noqa: BLE001
        res["llms_txt"] = None
    return res


def check_sitemap(url):
    p = urllib.parse.urlparse(url)
    root = f"{p.scheme}://{p.netloc}"
    res = {"sitemap_url": root + "/sitemap.xml"}
    try:
        _, _, body = fetch(root + "/sitemap.xml", accept="application/xml")
    except Exception as e:  # noqa: BLE001
        res["error"] = str(e)[:200]
        return res
    res["has_video_namespace"] = "sitemap-video" in body
    children = re.findall(r"<loc>([^<]+)</loc>", body)
    res["child_sitemaps"] = len(children)
    vid_hits = 0
    for child in [c for c in children if "product" in c][:1]:
        try:
            _, _, cb = fetch(child, accept="application/xml")
            vid_hits += cb.count("<video:video>")
            res["product_sitemap_checked"] = child
            res["has_video_namespace"] = res["has_video_namespace"] or "sitemap-video" in cb
        except Exception:  # noqa: BLE001
            pass
    res["video_entries_found"] = vid_hits
    return res


def main():
    ap = argparse.ArgumentParser(description="Moast video schema audit")
    ap.add_argument("urls", nargs="*", help="Product page URLs")
    ap.add_argument("--html", help="Audit a saved HTML file instead of fetching")
    ap.add_argument("--url", help="Page URL for --html (used to resolve links and Shopify JSON)")
    ap.add_argument("--sitemap", action="store_true", help="Also check sitemap.xml for video entries")
    args = ap.parse_args()

    results = []
    if args.html:
        with open(args.html, encoding="utf-8", errors="replace") as f:
            html = f.read()
        results.append(audit_page(args.url or "https://example.com/", html=html))
    for u in args.urls:
        if not u.startswith("http"):
            u = "https://" + u
        results.append(audit_page(u))
    if not results:
        ap.error("Give at least one URL or --html file")

    report = {"tool": "moast-video-schema-audit", "version": "1.4.0", "pages": results}
    first = results[0].get("final_url") or results[0]["url"]
    if results[0].get("fetched") and not args.html:
        report["ai_visibility"] = check_ai_access(first)
        report["ai_visibility"]["videos_with_text"] = sum(r.get("videos_with_text", 0) for r in results)
        report["ai_visibility"]["videos_total"] = sum(r.get("videos_detected_total", 0) for r in results)
    if args.sitemap:
        report["sitemap"] = check_sitemap(results[0].get("final_url") or results[0]["url"])
    json.dump(report, sys.stdout, indent=2, ensure_ascii=False)
    print()


if __name__ == "__main__":
    main()
