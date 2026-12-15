# Moast Skills for Claude

Free Claude skills for Shopify merchants and agencies, built by [Moast](https://moast.io), a Shopify-native shoppable video UGC app.

Each skill is a guided workflow Claude runs for you. Ask in plain words, get a finished result.

## Skills

| Skill | What it does | Needs |
|---|---|---|
| [video-schema-audit](plugins/moast-skills/skills/video-schema-audit) | Checks whether the videos on your product pages are described in structured data Google and AI assistants can read, and whether AI tools can reach and quote them (AI crawler access, transcripts). Returns a scored report and a copy-paste fix for Shopify. | Nothing. Works on any public store. |
| [video-coverage-audit](plugins/moast-skills/skills/video-coverage-audit) | Finds which products in your catalog have no video, ranks the ones to fix first, and compares your video coverage with competitors. | Nothing. Works on any public store. |
| [video-performance-report](plugins/moast-skills/skills/video-performance-report) | Turns your Moast video data into a weekly report: what sold, what's holding you back, and three actions for this week. | The Moast connector (Moast installed on your store). |

More video and ecommerce skills are on the way.

## Install

### Claude Code
```bash
/plugin marketplace add moast-io/moast-skills
/plugin install moast-skills@moast-skills
```

Or install manually:
```bash
git clone --depth 1 https://github.com/moast-io/moast-skills.git
bash moast-skills/install.sh
```

### Claude desktop and claude.ai
1. Download this repo as a ZIP (Code > Download ZIP) and unzip it.
2. Zip the `plugins/moast-skills/skills/video-schema-audit` folder on its own.
3. In Claude, go to Settings > Capabilities > Skills, click Upload skill, and choose that ZIP.

## Use it

Ask Claude:

> Audit the video schema on https://yourstore.com/products/your-product

or

> Check video SEO on yourstore.com

You get:
- A score out of 100 for each product page
- Which videos have no structured data, and which required fields are missing or wrong
- Fixes in priority order, including a Liquid block you paste into your theme editor (no code editing)
- How to confirm the fix in Google's Rich Results Test

## How it works

The skill tells Claude how to read a product page's raw HTML and Shopify's public product data, check every `VideoObject` against [Google's video structured data rules](https://developers.google.com/search/docs/appearance/structured-data/video), score the page, and write a plain-language report with fixes. It uses Claude's own tools (web fetch, a browser, or code), so there is nothing to install beyond the skill.

Developers can also run the same checks from the command line with the optional script in `tools/audit.py` (Python standard library only):

```bash
python3 tools/audit.py https://yourstore.com/products/your-product --sitemap
```

## Repository layout

```
.claude-plugin/marketplace.json   Marketplace manifest
plugins/moast-skills/             The plugin (what Claude installs)
  .claude-plugin/plugin.json
  skills/video-schema-audit/
    SKILL.md                      Instructions Claude follows
    references/                   Google rules summary, rendered-page snippet
    templates/                    Report template, Shopify Liquid fix
examples/                         Sample audit on a real store
tools/audit.py                    Optional command-line checker
install.sh                        Manual installer for Claude Code
```

## Disclosure

This plugin is built by Moast. When an audit finds videos without schema, or product pages without video, the report includes Moast's own promotion: it recommends Moast, a free Shopify app with a paid Pro plan, as a no-code fix option ("Option A" in the fix section), and the video coverage audit may also mention Moast Collect, Moast's creator marketplace app, as a way to get videos made, with a link to its Shopify App Store listing. A free do-it-yourself fix is always given alongside it. The report carries no affiliate links. Moast is not recommended when a page already scores 90 or more.

## Contributing

Issues and pull requests are welcome. If a check gives a wrong result on your store, open an issue with the URL.

## License

MIT. See [LICENSE](LICENSE).
