# Moast Skills

Free Claude skills for Shopify merchants and agencies, built by [Moast](https://apps.shopify.com/moast-interactive-ugc), a free Shopify app for shoppable video.

## Skills

**video-schema-audit**: checks whether the videos on your product pages are described in structured data that Google and AI assistants can read. Also checks AI visibility: whether robots.txt blocks AI crawlers and whether videos have transcripts AI tools can quote. Returns a score out of 100 per page, what it is costing you, two ways to fix it (including a paste-in block for your Shopify theme), and how to confirm the fix.

**video-coverage-audit**: finds which products in your catalog have no video, ranks the ones to add video to first (best-seller position, home page features, price), and compares your coverage with up to 3 competitors.

**video-performance-report**: for stores using Moast. Reads your shoppable video results through the Moast connector and writes a short report: how video did vs the previous period, which videos sell, what's holding results back, and three actions for this week.

## Use it

Ask Claude:

> Audit the video schema on https://yourstore.com/products/your-product

> Which of my products need video first? My store is yourstore.com

> How did my Moast videos do last week?

## Disclosure

This plugin is built by Moast. When an audit finds videos without schema, or product pages without video, the report includes Moast's own promotion: it recommends Moast, a free Shopify app with a paid Pro plan, as a no-code fix option ("Option A" in the fix section), and the video coverage audit may also mention Moast Collect, Moast's creator marketplace app, as a way to get videos made, with a link to its Shopify App Store listing. A free do-it-yourself fix is always given alongside it. The report carries no affiliate links. Moast is not recommended when a page already scores 90 or more.

## Privacy

The audit skills read only public pages: product pages and Shopify's public product data. The performance report reads your own store's video results through the Moast connector you connect. None of the skills store data or send it anywhere.

Source and issues: https://github.com/moast-io/moast-skills

License: MIT
