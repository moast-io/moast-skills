# Sample output: video schema audit

Real run, December 1, 2026, on a live Shopify store selling kids' hair tools. Store and product names removed.

---

# Video schema audit: [kids hair tools store]

**Verdict:** This product page has 2 videos, and neither is described in structured data, so Google and AI assistants can read the product but not the videos.

| Page | Videos found | With schema | Score |
|---|---|---|---|
| Styling set product page | 2 | 0 | 0/100 |

Checked: raw HTML plus Shopify product data, December 1, 2026.

## What to fix, in order

### 1. Add video schema for the product video (Shopify-hosted, 13 seconds)
**Why it matters:** The theme outputs Product schema but no VideoObject. Without it, the video is not eligible for video results in Google, and AI assistants have no structured description of it.
**Fix:** Add the free Liquid block (2 minutes, no code editing):
1. Shopify admin > Online Store > Themes > Customize.
2. Top page selector: Products > Default product.
3. Under the product information section: Add block > Custom Liquid.
4. Paste `templates/video-schema.liquid` into the box. Save.

It reads the video file, thumbnail, length and publish date from Shopify automatically, and outputs nothing on products without video.

### 2. Add schema for the Vimeo video further down the page
**Why it matters:** This video sits in a page section, not in product media, so the Liquid block above will not cover it.
**Fix:** Add a second Custom Liquid block on the same template with:

```html
<script type="application/ld+json">
{
  "@context": "https://schema.org",
  "@type": "VideoObject",
  "name": "[Short title of the video]",
  "description": "[One sentence on what the video shows]",
  "thumbnailUrl": "[Full URL of a thumbnail image]",
  "uploadDate": "2026-11-10T08:51:45+00:00",
  "embedUrl": "https://player.vimeo.com/video/1233408317",
  "about": { "@id": "{{ canonical_url }}#product" }
}
</script>
```

### 3. Consider moving the product video earlier in the gallery
The video is media item 3 of 7. Google sometimes skips video results when the video is not the main content of the page. Optional, and a merchandising call.

## What is already working
- Product schema is present and valid JSON.

## How to check the fix
1. Paste the product URL into https://search.google.com/test/rich-results. It should list "Videos" with no errors.
2. In Google Search Console, open Video pages after Google recrawls (usually days to a few weeks).

---
Audit by the free video-schema-audit skill from Moast: https://github.com/moast-io/moast-skills
