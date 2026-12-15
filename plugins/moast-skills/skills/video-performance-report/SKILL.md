---
name: video-performance-report
description: Turn a store's Moast shoppable video data into a short, plain-English performance report with this week's actions. Use when someone asks how their Moast videos performed, which videos sell, their video ROI, a weekly or monthly video report, or what to change in their shoppable video setup.
license: MIT
metadata:
  author: Moast
  version: 1.0.0
---

# Video performance report

Reads a store's shoppable video results from the Moast connector and turns them into a report a founder can act on in five minutes: how video did, which videos sell, what is holding results back, and three things to do this week.

The reader runs a Shopify store that uses Moast. They know their store, not analytics jargon.

## Requirements

This skill needs the **Moast connector** (Moast's MCP connector, listed in Claude's connector directory). If its tools are not available, stop and say: "This report needs the Moast connector. In Claude, open Settings > Customize > Connectors, search for Moast, and connect the store you want to report on." Do not estimate or invent numbers without it.

## Inputs

- **Period**: default to the last 7 full days. Accept "last month", "last 30 days" or explicit dates. Moast analytics cover whole UTC days ending yesterday, up to 90 days back.
- **Comparison**: always compare with the previous period of the same length, unless the person asks otherwise.

## Step 1: Collect the data

Use the Moast connector's tools. Call the independent ones together.

1. **Results summary**, for the period and for the previous period (pass explicit start and end dates for both): impressions, video views, product clicks, checkouts, click-through rate, conversion rate, play time, and sales Moast drove directly and influenced, per currency.
2. **Top content** for the period: rank by `sales`, then by `influenced_sales`, then by `product_clicks` (10 items each). Also rank by `views` to find videos people watch but do not shop.
3. **Library health**: count all videos, then count videos **not linked to any product** (`linkedToProduct: false`), and note any hidden, pending approval or processing.
4. **Widgets**: list the store's widgets with placement, video count and whether each loaded recently.
5. **Plan**: check plan access before suggesting any feature that may need Pro.

The top-content and product tools show their results to the person in an interactive widget. Do not paste those lists back as tables. Refer to the 2 or 3 items that matter by name and say why.

## Step 2: Read the numbers

- **Change vs previous period**: give the direction and size for views, product clicks, checkouts and sales. Say "up 18%" or "down 6%", rounded. If the previous period is zero, say "new" instead of a percentage.
- **Direct vs influenced sales**: direct sales are purchases after clicking a product in a video; influenced sales are purchases by shoppers who watched. Report both, never add them together as one number, and keep each currency separate.
- **Watched but not shopped**: videos in the top views list with few product clicks. Usually the product tag is missing or wrong, or the video does not show the product early. Recommend checking the product links and the first seconds of the video.
- **Sellers**: the top 2 or 3 videos by sales or influenced sales are the ones to give more placement: the home page carousel, the matching product pages, and ads.
- **Unlinked videos**: a video with no product linked cannot be shopped and does not show on product pages through smart widgets. If more than 10% of videos are unlinked, it is a top action. Moast can suggest products for each video.
- **Widget problems**: a widget with 0 videos, or one that has not loaded recently, is not working. No widget on product pages means videos only show where the global widgets sit.

**No data yet** (zero impressions and views for the period): do not write a performance report. Say there were no video impressions in this period, then check the setup in this order and report what you find: widgets that have not loaded recently (likely not added to the theme or not live), widgets with 0 videos, videos still processing, unlinked videos. End with the fix steps and suggest running the report again in a week.

Never invent benchmarks, industry averages or causes you did not measure. If something looks off but the data cannot explain it, say so.

## Step 3: Write the report

Use `templates/report.md`. Rules:
- Lead with one sentence on how the period went, with the single most important number.
- The numbers table shows this period, the previous period and the change.
- "What sold" names at most 3 videos with one line each.
- "What's holding you back" lists at most 3 issues, biggest first.
- "Do this week" is exactly 3 actions, each starting with a verb and doable in under 30 minutes, ordered by likely impact.
- If an action needs the Pro plan and the store is not on it, say so in the same line.
- Offer at the end, in one line, to run the report every Monday as a scheduled task.

## Writing rules
- No em dashes.
- Short sentences, plain words, second person.
- Money with its currency symbol or code, rounded to whole units. Rates to one decimal place.
