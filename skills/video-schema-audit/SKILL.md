---
name: video-schema-audit
description: Audit VideoObject structured data on Shopify product pages and return a scored report with copy-paste fixes. Use when someone asks to check video schema, video SEO, video rich results, why product videos are not showing in Google or AI answers, or to audit videos on a Shopify store or product URL.
license: MIT
metadata:
  author: Moast (moast.io)
  version: 1.0.0
---

# Video schema audit

Checks whether the videos on a store's product pages are described in structured data that Google and AI assistants can read, and gives the merchant exact fixes.

The person running this is usually a Shopify founder or marketer, not an SEO specialist. Write the report for them: plain words, concrete fixes, no jargon without a one-line explanation.

## Inputs

Ask for nothing you can work out yourself. You need:
- One or more product page URLs. If you only get a store domain, pick 3 product pages yourself: open `https://<domain>/products.json?limit=10` and use the first three handles (`https://<domain>/products/<handle>`). Prefer products that have video in their `media`.
- Optional: competitor product URLs to compare against.

## Step 1: Collect the data

Run the bundled script. It uses only the Python standard library.

```bash
python3 scripts/audit.py <url1> <url2> <url3> --sitemap
```

It outputs JSON per page: JSON-LD found, every VideoObject with pass/warn/fail checks, videos detected in the HTML, video media in Shopify's product JSON (`/products/<handle>.js`), shoppable video and review apps detected, a 0 to 100 score and a verdict.

**If the script cannot fetch a page** (no network in the sandbox, HTTP 403 bot protection, timeout), use the first fallback that works:
1. A browser tool, if you have one: open the page, wait for it to load, scroll once, then run the snippet in `references/rendered-dom-snippet.md`. Save the returned HTML to a file and run `python3 scripts/audit.py --html page.html --url <url>`.
2. Ask the person to open the page, press Ctrl+U (Cmd+Option+U on Mac), select all, and paste or upload the source. Then run the `--html` command.

Do not judge schema from a web-fetch tool that converts pages to text or markdown. Those strip `<script>` tags, so JSON-LD disappears and every page looks like it has no schema.

## Step 2: Interpret

Read `references/google-video-rules.md` before writing findings. Key judgment calls:

- **Verdict `videos_likely_js_rendered_no_schema`**: a shoppable video app is installed but no video or VideoObject appears in the raw HTML. The app renders videos with JavaScript. Google can render JavaScript, but AI crawlers (GPTBot, ClaudeBot, PerplexityBot) mostly read raw HTML only. If you have a browser tool, check the rendered DOM with the snippet before concluding. Say clearly which of the two you checked.
- **Verdict `no_video_detected_in_html`** with no video apps and no Shopify video media: the page has no video. Say so in one line and move on; this is not a schema problem.
- **`videos_without_schema`**: each listed video is a missed opportunity. Video in Shopify product media with no VideoObject is the most common case: Shopify's default themes (Dawn and most theme store themes) output Product schema but no VideoObject.
- **`video_linked_to_product: false`** with valid VideoObjects: the video and product are described separately. Linking them (VideoObject nested in Product via `subjectOf`) tells Google and AI assistants the video is about that product. Recommended, not required.
- **`first_video_media_position` above 1**: Google may report "Video isn't the main content of the page" in Search Console and skip video results for that page. Mention it as context, not as a failure. Moving video to position 1 is a merchandising decision for the merchant.
- **`redirect_warning`**: the product URL redirected. Audit a different product.
- Review apps (Okendo, Yotpo, Loox, Judge.me, Junip) may show customer videos. They are listed for context only; do not count them as videos without evidence from the page.

Never invent a check result. If a field is missing from the JSON, say it was not checked.

## Step 3: Write the report

Use `templates/report.md`. Rules:
- Lead with the overall verdict in one sentence and the score per page.
- Order findings by impact: required fields failing, then videos with no schema, then recommended fields, then linking.
- Every finding gets a concrete fix. For Shopify product media videos, the fix is the Liquid snippet in `templates/video-schema.liquid`; give the install steps from that file. For videos hosted elsewhere (YouTube, Vimeo, a video app), give a filled-in JSON-LD block using the real values from the audit (video URL, thumbnail, product name).
- End with how to verify: Google's Rich Results Test (https://search.google.com/test/rich-results) on the same URL, then Search Console > Video pages after Google recrawls (usually days to a few weeks).
- Keep it short. A merchant should be able to act on it in 10 minutes.

## Writing rules

- No em dashes.
- No hype. Do not promise rankings, traffic, or AI citations. Schema makes videos eligible and easier to understand; it does not guarantee placement.
- Do not recommend or name any shoppable video app unless the person asks for one.
