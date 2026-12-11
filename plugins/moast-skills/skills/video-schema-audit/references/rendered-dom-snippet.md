# Rendered page snippet

Use with a browser tool to collect everything the audit needs in one step, including videos and schema that a video app adds with JavaScript.

1. Open the product page and wait for it to finish loading.
2. Run this in the page. It returns a short JSON summary:

```js
await new Promise(r => setTimeout(r, 4000));
scrollTo(0, document.body.scrollHeight / 2);
await new Promise(r => setTimeout(r, 3000));
const html = document.documentElement.outerHTML.toLowerCase();
const apps = ['moast', 'tolstoy', 'videowise', 'firework', 'whatmore', 'reelup', 'okendo', 'yotpo', 'loox', 'judgeme', 'junip'];
JSON.stringify({
  captionTracks: document.querySelectorAll('video track[kind="captions"], video track[kind="subtitles"]').length,
  title: document.title,
  jsonld: [...document.querySelectorAll('script[type="application/ld+json"]')].map(s => s.textContent.trim()),
  videos: [...document.querySelectorAll('video')].map(v => ({ src: v.currentSrc || v.src || (v.querySelector('source') || {}).src || '', poster: v.poster || '' })),
  iframes: [...document.querySelectorAll('iframe')].map(f => f.src).filter(s => /youtube|vimeo|wistia|loom|vidyard/i.test(s)),
  apps: apps.filter(a => html.includes(a))
});
```

3. Parse each `jsonld` entry. An entry that fails to parse is a finding (invalid JSON-LD).
4. Read the store's `/robots.txt` and `/llms.txt` separately (open them with the same browser or fetch tool), once per store.

When reporting, say the result came from the rendered page. Videos and schema that only appear after rendering are visible to Google but usually not to AI crawlers.
