# Rendered DOM snippet

Use with a browser tool when the script cannot fetch the page, or to check whether a video app adds videos or schema after JavaScript runs.

1. Open the product page and wait for it to finish loading.
2. Run this in the page:

```js
await new Promise(r => setTimeout(r, 4000));
window.scrollTo(0, document.body.scrollHeight / 2);
await new Promise(r => setTimeout(r, 3000));
document.documentElement.outerHTML;
```

3. Save the returned string as `page.html` and run:

```bash
python3 scripts/audit.py --html page.html --url <product url>
```

If the result is too large for your tool, run this smaller version instead, which returns only what the audit needs:

```js
await new Promise(r => setTimeout(r, 4000));
window.scrollTo(0, document.body.scrollHeight / 2);
await new Promise(r => setTimeout(r, 3000));
const ld = [...document.querySelectorAll('script[type="application/ld+json"]')].map(s => s.outerHTML).join('\n');
const vids = [...document.querySelectorAll('video')].map(v => `<video src="${v.currentSrc || v.src || ''}" poster="${v.poster || ''}"></video>`).join('\n');
const frames = [...document.querySelectorAll('iframe')].map(f => `<iframe src="${f.src}"></iframe>`).join('\n');
`<html><head><title>${document.title}</title>${ld}</head><body>${vids}${frames}</body></html>`;
```

When reporting, say the result came from the rendered page. Videos and schema that only appear after rendering are visible to Google but usually not to AI crawlers.
