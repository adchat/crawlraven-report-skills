# CrawlRaven SEO report skills for Claude

14 free Claude skills that build client-ready SEO report decks (an editable PowerPoint `.pptx` plus a PDF) from a site's real Search Console and GA4 data. Made by [CrawlRaven](https://crawlraven.com) for SEO agencies, consultants and in-house teams.

See every report, with sample decks and slide-by-slide notes: **[crawlraven.com/seo-reports](https://crawlraven.com/seo-reports)**

## The skills

| Report | What it's for | Source | Download |
|---|---|---|---|
| [Monthly SEO report](https://crawlraven.com/seo-reports/monthly-seo-report-template) | Monthly client update: wins, traffic, rankings, work delivered, next month | [`skills/monthly-seo-report`](skills/monthly-seo-report) | [monthly-seo-report.zip](https://crawlraven.com/templates/seo-reports/skills/monthly-seo-report.zip) |
| [SEO opportunity report](https://crawlraven.com/seo-reports/seo-audit-report-template-for-prospects) | The free audit an agency sends a prospect | [`skills/seo-opportunity-report`](skills/seo-opportunity-report) | [seo-opportunity-report.zip](https://crawlraven.com/templates/seo-reports/skills/seo-opportunity-report.zip) |
| [Month-1 SEO strategy](https://crawlraven.com/seo-reports/seo-strategy-report-template) | Strategy and roadmap deck for a new client | [`skills/seo-month-1-strategy`](skills/seo-month-1-strategy) | [seo-month-1-strategy.zip](https://crawlraven.com/templates/seo-reports/skills/seo-month-1-strategy.zip) |
| [90-day SEO review](https://crawlraven.com/seo-reports/seo-onboarding-report-template) | Proves early momentum against the pre-engagement baseline | [`skills/seo-90-day-review`](skills/seo-90-day-review) | [seo-90-day-review.zip](https://crawlraven.com/templates/seo-reports/skills/seo-90-day-review.zip) |
| [6-month SEO review](https://crawlraven.com/seo-reports/seo-review-template-for-renewals) | Renewal-time review against the baseline | [`skills/seo-6-month-review`](skills/seo-6-month-review) | [seo-6-month-review.zip](https://crawlraven.com/templates/seo-reports/skills/seo-6-month-review.zip) |
| [Executive SEO QBR](https://crawlraven.com/seo-reports/executive-seo-report-template) | Quarterly business review for a CEO or board | [`skills/seo-executive-qbr`](skills/seo-executive-qbr) | [seo-executive-qbr.zip](https://crawlraven.com/templates/seo-reports/skills/seo-executive-qbr.zip) |
| [Small business SEO report](https://crawlraven.com/seo-reports/small-business-seo-report-template) | Plain-language monthly report for local or small business owners | [`skills/seo-small-business-report`](skills/seo-small-business-report) | [seo-small-business-report.zip](https://crawlraven.com/templates/seo-reports/skills/seo-small-business-report.zip) |
| [Traffic drop report](https://crawlraven.com/seo-reports/seo-report-template-traffic-drop) | Explains a fall in Google traffic and the recovery plan | [`skills/seo-traffic-drop-report`](skills/seo-traffic-drop-report) | [seo-traffic-drop-report.zip](https://crawlraven.com/templates/seo-reports/skills/seo-traffic-drop-report.zip) |
| [Link building report](https://crawlraven.com/seo-reports/link-building-report-template) | Links earned, verified live, their quality and what moved | [`skills/seo-link-building-report`](skills/seo-link-building-report) | [seo-link-building-report.zip](https://crawlraven.com/templates/seo-reports/skills/seo-link-building-report.zip) |
| [Keyword ranking report](https://crawlraven.com/seo-reports/keyword-ranking-report-template) | Where the site ranks for target and top searches | [`skills/seo-keyword-ranking-report`](skills/seo-keyword-ranking-report) | [seo-keyword-ranking-report.zip](https://crawlraven.com/templates/seo-reports/skills/seo-keyword-ranking-report.zip) |
| [AI visibility report](https://crawlraven.com/seo-reports/ai-visibility-report-template) | Clicks and appearances from Google's AI answers and AI assistant visits | [`skills/seo-ai-visibility-report`](skills/seo-ai-visibility-report) | [seo-ai-visibility-report.zip](https://crawlraven.com/templates/seo-reports/skills/seo-ai-visibility-report.zip) |
| [Site migration report](https://crawlraven.com/seo-reports/site-migration-seo-report-template) | Redesign, domain move, platform change or URL restructure | [`skills/seo-site-migration-report`](skills/seo-site-migration-report) | [seo-site-migration-report.zip](https://crawlraven.com/templates/seo-reports/skills/seo-site-migration-report.zip) |
| [SEO forecast and ROI report](https://crawlraven.com/seo-reports/seo-forecast-roi-report-template) | Forecast for budget approval or an upsell | [`skills/seo-forecast-roi-report`](skills/seo-forecast-roi-report) | [seo-forecast-roi-report.zip](https://crawlraven.com/templates/seo-reports/skills/seo-forecast-roi-report.zip) |
| [Content audit report](https://crawlraven.com/seo-reports/content-audit-report-template) | Which pages to refresh, merge, keep or remove | [`skills/seo-content-audit-report`](skills/seo-content-audit-report) | [seo-content-audit-report.zip](https://crawlraven.com/templates/seo-reports/skills/seo-content-audit-report.zip) |

## How to use a skill

1. **Connect CrawlRaven in Claude.** In Claude's settings, add CrawlRaven as a connector and sign in with your CrawlRaven account ([connection guide](https://crawlraven.com/docs/mcp-connections)). You only do this once. The skills read data through it and never invent numbers.
2. **Upload the skill.** Download the report's zip from the table above. In Claude, open Settings, go to Capabilities and upload it under Skills without unzipping it. Switch on code execution in the same place.
3. **Ask for the report.** Start a new chat and ask for the report for your client's site. Claude asks a few questions first (which work to count, the goal, the brand colours), then builds the deck.

## What's inside each skill

- `SKILL.md`: the instructions Claude follows, step by step
- `references/`: the deck's data format, output rules and, for some reports, the scoring method
- `scripts/`: `build_deck.py` (builds the `.pptx`) and `export.py` (the PDF)
- `examples/`: a worked example on sample data for `example.com`

## Feedback

Found a bug or want another report type? [Open an issue](https://github.com/adchat/crawlraven-report-skills/issues).

## Licence

MIT. See [LICENSE](LICENSE).
