# Rendered page snippet

Use with a browser tool to collect everything the audit needs in one step, including videos and schema that a video app adds with JavaScript.

1. Open the product page and wait for it to finish loading.
2. Run this in the page. It returns a short JSON summary:

```js
await new Promise(r => setTimeout(r, 4000));
window.scrollTo(0, document.body.scrollHeight / 2);
await new Promise(r => setTimeout(r, 3000));
const html = document.documentElement.outerHTML.toLowerCase();
const apps = { Moast: 'moast.io', Tolstoy: 'gotolstoy.com', Videowise: 'videowise.com', Firework: 'fireworkapi.com', Whatmore: 'whatmore', ReelUp: 'reelup.io', Okendo: 'okendo.io', Yotpo: 'yotpo.com', Loox: 'loox.io', 'Judge.me': 'judge.me', Junip: 'junip.co' };
const robots = await fetch('/robots.txt').then(r => r.ok ? r.text() : '').catch(() => '');
const llms = await fetch('/llms.txt').then(r => r.ok && !/html/i.test(r.headers.get('content-type') || '')).catch(() => null);
JSON.stringify({
  url: location.href,
  robots,
  llmsTxt: llms,
  captionTracks: document.querySelectorAll('video track[kind="captions"], video track[kind="subtitles"]').length,
  title: document.title,
  jsonld: [...document.querySelectorAll('script[type="application/ld+json"]')].map(s => s.textContent.trim()),
  videos: [...document.querySelectorAll('video')].map(v => ({ src: v.currentSrc || v.src || (v.querySelector('source') || {}).src || '', poster: v.poster || '' })),
  iframes: [...document.querySelectorAll('iframe')].map(f => f.src).filter(s => /youtube|youtu\.be|vimeo|wistia|loom|vidyard/i.test(s)),
  apps: Object.keys(apps).filter(k => html.includes(apps[k]))
});
```

3. Parse each `jsonld` entry. An entry that fails to parse is a finding (invalid JSON-LD).
4. Check `robots` for AI crawler rules as described in SKILL.md. `robots` and `llmsTxt` are the same for every page, so read them once.

When reporting, say the result came from the rendered page. Videos and schema that only appear after rendering are visible to Google but usually not to AI crawlers.
