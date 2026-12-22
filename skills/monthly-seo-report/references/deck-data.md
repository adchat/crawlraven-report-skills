# Deck data: the shape of report.json

`scripts/build_deck.py` reads this file and builds the deck. `examples/example-com-monthly.json` is a complete sample for a made-up store. Copy its structure, never its numbers, goal or brand.

Every slide except the cover is optional: leave its key out to skip it. Image paths are relative to `report.json`.

```jsonc
{
  "site": "example.com",
  "client": "Example",                       // name on the cover and in the footer
  "agency": "Agency name",                   // ASK the user. Leave out if none: the cover drops "Prepared by"
  "period": {"start": "12 Nov 2026", "end": "9 Dec 2026", "compare_start": "15 Oct", "compare_end": "11 Nov", "month": "December 2026"},
  "brand": {                                 // from the client's site (SKILL.md step 3), or the user's override
    "logo": "logo.png",                      // PNG or JPG (WebP converted; SVG only with cairosvg)
    "primary": "#5E17EB",                    // main brand colour: top bar, first tile, charts
    "secondary": "#8C52FF",                  // optional second colour
    "soft": "#EFE8FF",                       // optional light tint for panels (made from secondary if left out)
    "font": "DM Sans",                       // optional
    "source": "where each came from"         // not shown; say it in the chat
  },
  "source": "Google Search Console and GA4 via CrawlRaven",
  "cover_note": "presenter note",
  "slides": {
    // 1. Wins: up to 4 tiles, 2 by 2. The first tile is filled with the brand colour
    "highlights": {
      "headline": "Full-sentence takeaway.",
      "wins": [{"big": "+179%", "label": "Clicks to the free tools", "sub": "492 to 1,374 across 10 tools"}],
      "note": "..."
    },
    // 2. Weekly trend: 4 weeks this period against 4 weeks the period before (plain numbers)
    "trend": {
      "headline": "...", "categories": ["12 Nov", "19 Nov", "26 Nov", "3 Dec"],
      "current": [3615, 3494, 3638, 3460], "previous": [3441, 3689, 4132, 4686],
      "current_label": "12 Nov to 9 Dec", "previous_label": "15 Oct to 11 Nov",
      "kpis": [{"label": "Clicks", "now": "14,207", "change": "-10.9%", "good": false}],   // up to 3
      "callout": "one line under the chart (a Google update, a peak)", "note": "..."
    },
    // 3. Goal: ONLY with a goal the user gave. Values are plain numbers
    "goal": {
      "headline": "...", "categories": ["19 Aug", "16 Sep", "14 Oct", "11 Nov", "9 Dec"],   // 28-day block end dates
      "actual": [10521, 11878, 13056, 15948, 14207],
      "on_track": [10521, 11364, 12206, 13049, 13891],      // straight line from the first block to the goal
      "start_value": 10521, "now_value": 14207, "on_track_value": 13891,
      "goal_value": 20000, "goal_date": "Jun 2027", "goal_label": "Goal: 20,000 clicks a month",
      "caption": "line under the chart", "note": "..."
      // "example": true marks a made-up goal (sample decks only). Never set it in a real report
    },
    // 4. What grew: up to 5 pages; before and now are plain click counts
    "grew": {
      "headline": "...", "before_label": "15 Oct to 11 Nov", "now_label": "12 Nov to 9 Dec",
      "pages": [{"label": "Short page name", "before": 272, "now": 588, "change": "+116%", "detail": "Position 7.0 to 3.8"}],
      "screenshot": "top-page.png", "screenshot_caption": "example.com/page",   // optional
      "note": "..."
    },
    // 5. Rankings: the page-one count, and up to 4 position climbs (plain numbers, lower is better)
    "rankings": {
      "headline": "...",
      "stat": {"big": "141", "label": "searches reached Google's first page this month", "sub": "136 of them had no impressions the month before."},
      "queries": [{"label": "youtube monetization checker", "before": 21.5, "now": 10.7}],
      "note": "..."
    },
    // 6. What was published: up to 2 stats and 4 items (SKILL.md step 2b). First stat = total items. date is "3 Dec", or "New"/"Updated" when only "first seen in Google" is known
    "shipped": {
      "headline": "...",
      "stats": [{"big": "55", "label": "pages started showing in Google"}],
      "items": [{"date": "28 Nov", "title": "Page title", "page": "/path", "result": "Position 4.0, 68 clicks", "screenshot": "shot.png"}],
      "source_note": "From your content log / From GitHub commits to /content/blog / From the sitemap, checked against each page's own dates; plus any [ADD] gap", "note": "..."
    },
    // 7. One thing to fix: the setback with its evidence, and the fix with a date (required)
    "fix": {
      "headline": "...",
      "problem": {"label": "Organic sign-ups", "before": "748", "now": "516", "change": "-31%", "why": "the evidence"},
      "action": {"what": "the fix, on which page", "when": "Live by 19 Dec", "measure": "how we'll know it worked"},
      "note": "..."
    },
    // 8. Next month: up to 3 actions (4 at most)
    "next": {"headline": "...", "actions": [{"title": "One plain line", "why": "the reason, with a number", "when": "19 Dec"}], "note": "..."}
  },
  "invoice_summary": "Under 120 words. Goes in the chat, not the deck."
}
```

Rules:
- Strings are shown as written, so format numbers yourself (14,207, 0.88%, 1.62M).
- `good` is from the client's view: fewer clicks is `false`, a lower (better) position is `true`, no real change is `null`.
- Keep page and search labels short (under 30 characters) so the charts stay readable.
- The builder prints `WARNING` lines (missing logo or screenshot, a fix with no date, a slide with no headline, unknown slide keys). Fix each one and rebuild.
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
