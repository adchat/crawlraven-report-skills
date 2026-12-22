# Deck data: the JSON `scripts/build_deck.py` reads

One JSON file per report. Top level:

```jsonc
{
  "client": "Example Running Co.",                    // name on the cover and footer
  "site": "example.com",
  "report_title": "SEO opportunity report",  // small caps line on the cover
  "cover_title": "Where example.com can grow",   // big cover line (default: period.month)
  "cover_subtitle": "Prepared 15 Dec 2026",  // optional (default: period dates)
  "period": {"start": "12 Nov 2026", "end": "9 Dec 2026", "month": "December 2026",
             "compare_start": "15 Oct 2026", "compare_end": "11 Nov 2026"},   // optional
  "agency": "Example SEO Agency",                       // "Prepared by …" (optional)
  "source": "Google Search Console and GA4 via CrawlRaven",   // data line on the cover
  "footer": "Example Running Co. · Q4 2026",          // optional (default: client · period)
  "brand": {"primary": "#E11D48", "secondary": "#7C3AED", "logo": "assets/logo.png",
            "heading_font": "Montserrat", "body_font": "Roboto"},   // fonts optional: these are the defaults
  "white_label": false,                      // true = no CrawlRaven branding anywhere (paid CrawlRaven plans only)
  "cover_note": "speaker notes for the cover",
  "slides": [ { "type": "...", ... }, ... ]  // in order; any type can repeat
}
```

Every slide takes `eyebrow` (small caps label above the headline), `headline` (a full-sentence takeaway, required) and `note` (speaker notes). Numbers shown as text are formatted strings ("14,207", "+179%"); chart values are plain numbers. `good: true | false | null` colours a change green, red or grey from the client's point of view. `status` is `good | warn | bad` (also accepted: pass/ok/done, medium/watch/partial, fail/high/critical/missing).

## Types

| type | Use it for | Fields |
|---|---|---|
| `tiles` (alias `wins`, `highlights`) | Big numbers, up to 4; the first is the strongest | `wins: [{big, label, sub}]` |
| `statement` | Executive one-liner, optional tiles under it | `text`, `tiles: [{big, label, sub}]` (max 4, one row) |
| `trend` | A line over time, optionally vs the previous period, with up to 3 KPIs at the side | `categories: [str]`, `current: [n]`, `previous: [n]` (optional), `metric_label` ("Clicks per week"), `current_label`, `previous_label`, `kpis: [{label, now, change, good}]`, `callout` |
| `goal` | Progress to a goal since the start | `categories`, `actual: [n]`, `on_track: [n]`, `start_value`, `now_value`, `goal_value`, `goal_date`, `on_track_value`, `actual_label`, `goal_label`, `caption`, `example: true` (marks a sample goal) |
| `bars` (alias `grew`) | Before/now bars for up to 5 items, plus a change list and an optional screenshot | `pages: [{label, before, now, change, good, detail}]`, `before_label`, `now_label`, `screenshot`, `screenshot_caption` |
| `positions` (alias `rankings`) | Google position before → now for up to 5 searches, with a big stat | `stat: {big, label, sub}`, `queries: [{label, before, now}]` |
| `compare` | Clustered bars, several series (client first, in brand colour; others grey). For competitors, before/after, breakdowns | `categories: [str]` (max 8), `series: [{name, values}]` (max 4), `horizontal` (default true), `number_format`, `takeaways: [{change, good, label, detail}]`, `caption` |
| `scorecard` | Scored areas (website health, readiness), each 0 to 100, with an optional overall score | `overall: {big: 77, label, sub}`, `items: [{area, score, finding}]` (max 6). Scores from `references/scoring.md`; the colour comes from the band (80+ Good, 50 to 79 Needs work, under 50 Poor). Area names are short labels ("Google access", "Mobile speed") |
| `table` | Rows and columns: issues, competitors, keywords, links | `columns: [str]`, `rows: [[cell]]` (max 8; a cell can be `{text, status}`), `widths: [n]`, `highlight_row`, `caption` |
| `cards` | 2 to 4 side-by-side cards: quick wins, pillars, ruled-out causes, wins/needs-work | `cards: [{tag, big, title, body (str or [str]), status}]` |
| `timeline` | Phases left to right: 30/60/90 days, roadmap, what happened when | `phases: [{when, title, items: [str]}]` (max 4) |
| `work` (alias `shipped`) | The work done (proof of work), up to 4 items plus 2 stats | `stats: [{big, label}]`, `items: [{date, title, page, result, screenshot}]`, `source_note` |
| `setback` (alias `fix`) | One problem → its fix with a date | `problem: {label, now, change, before, why}`, `action: {what, when, measure}`, `problem_label`, `action_label`, `measure_label` |
| `actions` (alias `next`) | Up to 4 numbered next steps with dates | `actions: [{title, why, when}]` |
| `bullets` | A plain list (plain-language reports) | `items: [{title, detail}]` or `[str]` (max 5) |
| `cta` | Closing ask | `text`, `steps: [str]` (max 4), `contact` |

The builder prints `WARNING` lines (missing logo, a slide with no headline, a setback with no date, too many rows). Fix the cause and rebuild.

## The closing slide (added automatically)

Every deck ends with a closing slide: "Thank you / Questions?", "Reach out to us for any questions you may have.", the agency's contact, **Prepared by** (agency), **Prepared for** (client), **Data sources**, and **Powered by CrawlRaven** at the bottom. You don't add it to `slides`. To change its text, add a top-level block (every field is optional):

```jsonc
"closing": {
  "title": "Questions?",                                   // big line
  "message": "Reach out to us for any questions you may have.",
  "contact": "hello@agency.example",                          // agency email or phone
  "website": "agency.example",
  "sources": ["Google Search Console", "Google Analytics 4", "CrawlRaven site audit"]   // default: the top-level "source", split on ";"
}
```

`"closing": false` leaves it out (only if the user asks).

`timeline` phases also take `outcome` (one short line shown at the bottom of the card, e.g. "Google can render every page").

## Fonts

Headlines, cover titles and big numbers use **Montserrat**; everything else uses **Roboto**. Both are free Google Fonts. `export.py` installs them before making the PDF, so the PDF always looks right. Anyone editing the .pptx should install them from fonts.google.com, or PowerPoint falls back to a similar font. Set `brand.heading_font` / `brand.body_font` only when the user asks for the client's own fonts.

## White-label

`"white_label": true` removes CrawlRaven everywhere it appears: the "This report is powered by CrawlRaven" block on the closing slide, and "via CrawlRaven" in the cover's data line and the closing slide's sources. White-label is a paid CrawlRaven feature: set it only when the user's CrawlRaven account is on a paid plan (see SKILL.md).
