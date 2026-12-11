# Video schema block for Shopify

Paste the code below into a **Custom Liquid** block on your product template. It adds a VideoObject for every video in the product's media (Shopify-hosted, YouTube or Vimeo), linked to the product, and outputs nothing on products without video.

## Add it to your theme (about 2 minutes, no code editing)
1. Shopify admin > Online Store > Themes > Customize.
2. Top page selector: Products > Default product.
3. Under the product information section, click Add block > Custom Liquid. (No Custom Liquid block? Use Add section > Custom Liquid.)
4. Paste the code. Save.
5. Repeat for any other product templates.
6. Test a product page with video in Google's Rich Results Test (search for "Rich Results Test").

## Code

```liquid
{%- assign mv_found = false -%}
{%- for media in product.media -%}
  {%- if media.media_type == 'video' or media.media_type == 'external_video' -%}
    {%- assign mv_found = true -%}
    {%- break -%}
  {%- endif -%}
{%- endfor -%}
{%- if mv_found -%}
  {%- assign mv_tz_raw = product.published_at | date: '%z' -%}
  {%- assign mv_tz = mv_tz_raw | slice: 0, 3 | append: ':' -%}
  {%- assign mv_tz_min = mv_tz_raw | slice: 3, 2 -%}
  {%- assign mv_tz = mv_tz | append: mv_tz_min -%}
  {%- assign mv_upload = product.published_at | date: '%Y-%m-%dT%H:%M:%S' | append: mv_tz -%}
  {%- assign mv_desc = product.description | strip_html | strip_newlines | strip | truncate: 300 -%}
  {%- if mv_desc == blank -%}{%- assign mv_desc = product.title -%}{%- endif -%}
  {%- assign mv_count = 0 -%}
  {%- comment -%} Protocol of the store's own address, for image links Shopify returns without one {%- endcomment -%}
  {%- assign mv_proto = request.origin | split: '//' | first -%}
<script type="application/ld+json">
{
  "@context": "https://schema.org",
  "@graph": [
  {%- for media in product.media -%}
    {%- if media.media_type == 'video' or media.media_type == 'external_video' -%}
      {%- assign mv_count = mv_count | plus: 1 -%}
      {%- assign mv_name = media.alt -%}
      {%- if mv_name == blank or mv_name == product.title -%}
        {%- assign mv_name = product.title | append: ' video' -%}
        {%- if mv_count > 1 -%}{%- assign mv_name = mv_name | append: ' ' | append: mv_count -%}{%- endif -%}
      {%- endif -%}
      {%- assign mv_thumb = media.preview_image | image_url: width: 1280 -%}
      {%- assign mv_thumb_start = mv_thumb | slice: 0, 2 -%}
      {%- if mv_thumb_start == '//' -%}{%- assign mv_thumb = mv_proto | append: mv_thumb -%}{%- endif -%}
      {%- if mv_count > 1 -%},{%- endif %}
    {
      "@type": "VideoObject",
      "name": {{ mv_name | json }},
      "description": {{ mv_desc | json }},
      "thumbnailUrl": {{ mv_thumb | json }},
      "uploadDate": {{ mv_upload | json }},
      {%- if media.media_type == 'video' -%}
        {%- assign mv_src = '' -%}
        {%- assign mv_best = 0 -%}
        {%- for source in media.sources -%}
          {%- if source.format == 'mp4' and source.height > mv_best -%}
            {%- assign mv_src = source.url -%}
            {%- assign mv_best = source.height -%}
          {%- endif -%}
        {%- endfor -%}
        {%- if mv_src == '' -%}{%- assign mv_src = media.sources.first.url -%}{%- endif -%}
        {%- assign mv_src_start = mv_src | slice: 0, 2 -%}
        {%- if mv_src_start == '//' -%}{%- assign mv_src = mv_proto | append: mv_src -%}{%- endif %}
      "contentUrl": {{ mv_src | json }},
        {%- if media.duration > 0 -%}
          {%- assign mv_secs = media.duration | divided_by: 1000 %}
      "duration": "PT{{ mv_secs }}S",
        {%- endif -%}
      {%- else %}
      "embedUrl": {{ media | external_video_url | json }},
      {%- endif %}
      "about": { "@id": {{ canonical_url | append: '#product' | json }} },
      "url": {{ canonical_url | json }}
    }
    {%- endif -%}
  {%- endfor %}
  ]
}
</script>
{%- endif -%}
```
