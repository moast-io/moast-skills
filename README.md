# Moast Skills for Claude

Free Claude skills for Shopify merchants and agencies, built by [Moast](https://moast.io), a Shopify-native shoppable video UGC app.

Each skill is a guided workflow Claude runs for you. Ask in plain words, get a finished result.

## Skills

| Skill | What it does | Needs |
|---|---|---|
| [video-schema-audit](skills/video-schema-audit) | Checks whether the videos on your product pages are described in structured data Google and AI assistants can read. Returns a scored report and a copy-paste fix for Shopify. | Nothing. Works on any public store. |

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
2. Zip the `skills/video-schema-audit` folder on its own.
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

The skill runs a small Python script (standard library only) that reads the page's raw HTML and Shopify's public product JSON, then checks every `VideoObject` against [Google's video structured data rules](https://developers.google.com/search/docs/appearance/structured-data/video). Claude turns the findings into a plain-language report.

When the page cannot be fetched directly, the skill falls back to a browser tool or pasted page source.

## Repository layout

```
.claude-plugin/        Claude Code plugin and marketplace manifests
skills/
  video-schema-audit/
    SKILL.md           Instructions Claude follows
    scripts/audit.py   Page fetcher and checker
    references/        Google rules summary, rendered-page snippet
    templates/         Report template, Shopify Liquid fix
examples/              Sample audits on real stores
install.sh             Manual installer for Claude Code
```

## Contributing

Issues and pull requests are welcome. If a check gives a wrong result on your store, open an issue with the URL.

## License

MIT. See [LICENSE](LICENSE).
