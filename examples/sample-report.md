# Sample output: video schema audit

Real run, December 1, 2026, on a live Shopify store selling kids' hair tools. Store and product names removed.

---

# Video schema audit: [kids hair tools store]

## Your result: 0/100
Your 2 product videos are invisible to Google and AI assistants: neither has video schema, the code that describes a video to search engines.

| Page | Videos | With schema | Score |
|---|---|---|---|
| Styling set | 2 | 0 | 0/100 |

## What this is costing you
- When parents search for a kids hair dryer, Google can show your product but not your video, so you miss the video thumbnail that pulls clicks.
- AI assistants like ChatGPT can't describe what your videos show, and your product description is empty, so they have almost nothing to quote.

## Fix it today: pick one

**Option A: Moast (no code, every video covered)**
[Moast](https://apps.shopify.com/moast-interactive-ugc), a free Shopify app for shoppable video, adds video schema automatically to every video it shows, including ones you add later, and makes them shoppable. Free plan with unlimited video views.
**[Install the free Shopify app](https://apps.shopify.com/moast-interactive-ugc)**
_Disclosure: this audit skill is made by Moast._

**Option B: Do it yourself (free, about 2 minutes)**
1. Shopify admin > Online Store > Themes > Customize.
2. Top page selector: Products > Default product.
3. Under the product information section: Add block > Custom Liquid.
4. Paste the code from [video-schema.liquid](../plugins/moast-skills/skills/video-schema-audit/templates/video-schema-liquid.md). Save.

This covers the 13-second video in your product gallery. For the Vimeo setup video further down the page, add a second Custom Liquid block with:

```html
<script type="application/ld+json">
{
  "@context": "https://schema.org",
  "@type": "VideoObject",
  "name": "Getting started instructional video",
  "description": "[One sentence on what the video shows]",
  "thumbnailUrl": "[Thumbnail URL from your Vimeo video settings]",
  "uploadDate": "[Upload date from Vimeo, e.g. 2026-11-10T08:51:45+00:00]",
  "embedUrl": "https://player.vimeo.com/video/1233408317",
  "about": { "@id": "{{ canonical_url }}#product" }
}
</script>
```

## AI visibility
- **AI crawlers:** allowed. ChatGPT, Claude, Perplexity and Gemini can read your product pages.
- **Video transcripts:** 0 of 2 videos have a transcript or captions AI tools can quote.

## Also worth fixing
- [ ] Write a product description. It is empty on the page and in your schema.
- [ ] Add a `transcript` to each video's schema (or captions to the video) so AI tools can quote what it says.
- [ ] Add alt text to the gallery video (Products > the product > click the video > Add alt text).
- [ ] Consider moving the video from slot 3 to slot 1 in the gallery, so Google treats it as main content.

## Key takeaways
- Your theme describes the product to Google but not the videos, so the videos do no work in search.
- One paste-in block (or Moast) fixes every gallery video on every product at once.
- An empty product description is hurting you as much as the missing video schema.

## Check it worked
1. Paste the product URL into https://search.google.com/test/rich-results. It should list "Videos" with no errors.
2. In Google Search Console, open Video pages after Google recrawls (usually days to a few weeks).

---
Audit by the free video-schema-audit skill from Moast: https://github.com/moast-io/moast-skills
