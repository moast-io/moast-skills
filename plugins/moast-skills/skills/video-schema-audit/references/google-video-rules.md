# Google VideoObject rules (summary)

Source: https://developers.google.com/search/docs/appearance/structured-data/video (checked December 2026). Re-check the source if a result looks surprising.

## Required (missing = not eligible for video rich results)
| Property | Rule |
|---|---|
| `name` | Title of the video. Unique per video. |
| `thumbnailUrl` | Absolute URL to a thumbnail image Googlebot can crawl. Can be a list. |
| `uploadDate` | ISO 8601 date and time the video was first published. Include a timezone (e.g. `2026-03-04T09:00:00-05:00`); without it Google assumes Googlebot's timezone. |

## Recommended
| Property | Rule |
|---|---|
| `contentUrl` | URL of the actual video file (e.g. `.mp4`, `.m3u8`). Google's preferred way to fetch the video. Must not point to the page. |
| `embedUrl` | URL of the player (e.g. `https://www.youtube.com/embed/ID`). Use when there is no file URL. Must not point to the page. |
| `description` | Plain text description of the video. |
| `duration` | ISO 8601 duration: `PT1M30S` is 1 min 30 s. The `T` is required before hours/minutes/seconds. |
| `interactionStatistic` | `InteractionCounter` with `WatchAction` and `userInteractionCount` (view count). |
| `creator` / `author` | Who made the video. Useful for UGC and creator attribution. |
| `expires` | Only if the video goes offline on a known date. |
| `hasPart` (Clip) | Key moments. Rarely relevant for short product videos. |

## Indexing basics
- The VideoObject must be on a page where the video can actually be watched.
- Googlebot must be able to fetch the thumbnail and the video file (not blocked by robots.txt or login).
- Google may skip video features when the video is not the main content of the page. On product pages this is common; Search Console shows it as "Video isn't the main content of the page". Schema still helps Google and AI assistants understand the video even when no video rich result shows.

## Linking video to product
Schema.org `Product` has no `video` property. The clean ways to connect them:
- Put the VideoObject in the Product's `subjectOf` (property inherited from Thing), or
- Give the Product an `@id` and reference it from the VideoObject's `about`.
Either is valid. The bundled Liquid snippet uses `about` with an `@id` reference (`<product url>#product`), so it never creates a second, incomplete Product item next to the theme's own Product schema.

## Split schema and plain URLs
- Nodes that share an `@id` are one entity, even in separate `<script>` blocks. An app block such as `{"@id": "https://store.com/products/x#product", "subjectOf": [{"@id": "https://store.com/videos/1"}]}` adds to the theme's Product with that `@id`.
- `about: "https://store.com/products/x"` (a plain string) may be read as text. `about: {"@id": "https://store.com/products/x#product"}` is an unambiguous link to the Product.

## Shopify specifics
- Shopify product media videos are served from `cdn.shopify.com/videos/...`. The Liquid `video` object exposes `sources` (file URLs), `preview_image` (thumbnail), `alt`, and `duration` (milliseconds).
- External product media (`external_video`) exposes `host` (youtube / vimeo) and `external_id`.
- Shopify has no upload date for a media item. Use the product's `published_at` as a reasonable, stable `uploadDate`.
- Most Shopify themes, including Dawn, output Product JSON-LD but no VideoObject.

## AI crawlers
Most AI crawlers (GPTBot, ClaudeBot, PerplexityBot) do not run JavaScript. Schema injected client-side by an app may be invisible to them even if Google sees it after rendering. Server-rendered JSON-LD (in the theme's Liquid) is the safest option.

| Crawler (robots.txt user-agent) | Serves |
|---|---|
| GPTBot, OAI-SearchBot, ChatGPT-User | ChatGPT |
| ClaudeBot, Claude-SearchBot | Claude |
| PerplexityBot | Perplexity |
| Google-Extended | Gemini (does not affect Google Search) |

- robots.txt rules (RFC 9309): a crawler uses the groups that name it, else the `*` groups. For a given path, the longest matching rule wins; on a tie, `Allow` wins. An empty `Disallow:` allows everything.
- On Shopify, robots.txt is customized through the theme template `robots.txt.liquid`. Shopify's default does not block AI crawlers.
- Shopify serves an `llms.txt` (agent instructions) for every store by default.
- `transcript` (Text) is a valid VideoObject property. A `<track kind="captions">` file on the video also gives search engines and AI tools readable text.
