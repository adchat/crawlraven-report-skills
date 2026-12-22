---
name: seo-content-audit-report
description: Build a client-ready content audit report (an editable PowerPoint .pptx plus a PDF) that decides which pages to refresh, merge, keep or remove, from live CrawlRaven data: pages losing Google clicks over 90 days, pages not updated in six months (sitemap dates), pages competing for the same searches (query mapping and CrawlRaven opportunities), pages shown often but rarely clicked, and stored site audit findings. Use when the user asks for a content audit, content pruning, a content refresh plan, keyword cannibalization report, "which posts should we update" or "what should we delete" for a site connected to CrawlRaven. Ends with a decision table and a dated plan. Always asks first which source proves the work done. Requires the CrawlRaven MCP connector and code execution.
license: Proprietary. Free to use with a CrawlRaven account.
metadata:
  author: CrawlRaven (Aditi Chaturvedi)
  version: 1.0.1
---

# CrawlRaven content audit report

**The reader** is a client with a lot of old content and no time to review it. **What the agency owner wants:** a short list of decisions (refresh, merge, keep, remove) backed by numbers for each page, with the biggest wins first and a dated plan.

**The deliverable is two downloadable files of the same deck**, plus a short summary in the chat:

| File | Made by | For |
|---|---|---|
| `<name>.pptx` | `scripts/build_deck.py` | Editing in PowerPoint or Keynote; charts stay editable |
| `<name>.pdf` | `scripts/export.py` | Sending to the client as is |

Every run ends with both files saved where the user can download them. Never hand back only markdown or slide text unless the user asks for text (then use `references/output-format.md`).

## The deck (6 slides plus the cover and the closing slide, light, in the client's brand)

| # | Slide (`type`) | What it shows |
|---|---|---|
| 0 | Cover | Client logo, "Content audit report", the window and the comparison, "Prepared by <agency>" |
| 1 | **Audit in numbers** (`tiles`) | Pages reviewed, pages losing clicks, pages not updated in 6 months, groups competing for one search |
| 2 | **Pages losing clicks** (`compare`) | Up to 5 pages, now vs before, with last-updated dates in the takeaways |
| 3 | **Pages competing for the same searches** (`cards`) | Up to 3 groups: merge, differentiate or keep, with the evidence |
| 4 | **Decisions** (`table`) | Up to 8 pages: clicks before → now, last updated, decision |
| 5 | **Plan** (`timeline`) | Merge, refresh, check, with outcomes |
| 6 | **Next month** (`actions`) | Up to 4 actions with reasons and dates |

Every slide has a **headline that states the takeaway as a full sentence**. A client who reads only the headlines should understand the result and what happens next.

## Step 1: Check the connector and find the site

1. You need the CrawlRaven tools (`list_websites`, `get_website_overview`, `get_search_performance`, `list_queries`, `list_pages`, `list_target_keywords`, `get_target_page_alignment`, `get_page_query_mapping`, `list_opportunities`, `list_annotations`, `get_analytics_summary`, `get_analytics_breakdown`, `get_generative_ai_performance`, `list_generative_ai_properties`, `list_site_audits`, `compare_site_audits`, `list_site_audit_findings`). If they are missing, stop and tell the user: "Connect CrawlRaven first: add `https://mcp.crawlraven.com/mcp` as a connector, then ask again." Never invent numbers.
2. Call `list_websites` and match the user's site by domain. If more than one could match, ask which.

## Step 2: Ask for what CrawlRaven doesn't know

**This step is a hard stop.** Send the questions below in ONE message, then end your turn and wait for the answer. Do not pull report data or build anything until the user replies. Never fill these in yourself, and never reuse values from the example file. Every question has a default, so "just build it" always works.

### The proof of work (ALWAYS ask, every run, first)

The work done (pages refreshed or merged recently) keeps the audit from flagging pages that were just fixed, so it is checked before any decision. Always ask where it should come from. This question is asked **even if the user already gave everything else**. The only exception: the user's request already names the source in words ("use the sitemap", "here's my log"). "Just build it" with no source named does **not** count; ask anyway.

> **Which source should I use as proof of the work done for this report?**
> 1. **This repo**: only when you are running inside a git repository (for example in Claude Code). Name it: "This repo (`<repo name>`): I'll read the commits to the content folder."
> 2. **Another GitHub repo**: tell me the repo, the folder the content lives in, and how a file maps to a live URL (for example `content/blog/<slug>.mdx` is `/blog/<slug>`).
> 3. **The sitemap** (suggested default): I'll pick what went live in the report window from <site>'s sitemap and show you the list to confirm.
> 4. **Another source**: a log you keep (Google Sheet, Excel or CSV file, Notion or Airtable page, dashboard). Send the link or the file.
> 5. **Several of these**: name them and I'll merge them without duplicates.

Leave option 1 out when you are not inside a git repository. Mark the sitemap as the suggested default if the user has no preference.

### The other inputs (in the same message, after the proof-of-work question)

- **Window**: "Default: the last 90 complete days, compared with the 90 days before."
- **Stale means**: "Default: last updated more than 6 months ago (from the sitemap's dates)."
- **Which pages**: "Default: every page with Search Console data. Tell me if a folder (for example /blog/) should be the only one." 
- **Removing pages**: "May I suggest removing pages, or only refresh and merge? Default: refresh and merge only; removals are listed as 'consider'." 
- **Agency name** for the cover ("Prepared by …"). Default: none, and the line is left off.
- **Agency contact** for the closing slide (an email, phone or booking link, and the website). Default: none; the closing slide still thanks them and invites questions.
- **Brand override** (optional): "I'll take the logo and colours from <site>. Send a logo file or hex colours if you want different ones."

If the user says "just build it" or "you decide", use every default (the sitemap for proof of work) and say so in the chat.

## Step 3: Get the brand from the site

Use the client's own look unless the user gave an override.

1. Fetch the homepage HTML (web fetch, or `curl -sL` in code execution).
2. **Logo**, in this order: an `<img>` or inline `<svg>` in the header whose `src`, `alt`, `class` or `id` contains "logo"; then `<link rel="apple-touch-icon">`; then the largest `<link rel="icon">`. Save it next to `report.json`. The builder takes PNG or JPG (WebP is converted). SVG works only if `cairosvg` is installed (`pip install cairosvg`); otherwise use the PNG icon. If no image can be downloaded, leave `logo` out and the client name appears as text.
3. **Colours**: `primary` is the main button or link colour (CSS variables like `--primary`, `--brand` or `--accent`, the call-to-action button's `background`, or `<meta name="theme-color">`). `secondary` is a second brand colour if there is one. Ignore black, white and greys. The builder darkens a colour that is too light for white text.
4. **Font**: not needed. Decks always use Montserrat (headlines) and Roboto (body) unless the user asks for the client's fonts.
5. Record where each came from in `brand.source`, and say it in the chat so the user can correct it.

## Step 4: Gather the data

Write down each number with its source as you go; slide notes need them. Use the same `start`/`end` on every call so windows match (CrawlRaven returns the previous window of the same length for comparison). Responses that are too long can come back without their rows: lower `limit` and follow `next_cursor` instead.

### Pages losing clicks and stale pages
- `list_pages` with `days: 90`, `trend: "declining"`, small `limit`, following `next_cursor` (all declining pages). Then the same with `updated_before` = today − 6 months and `date_status: ["dated"]` for the stale ones. Each row has clicks and position now and before, and `last_updated` (sitemap lastmod). `page_dates.counts` tells you how many pages were dated; if most pages share one date, don't trust the dates and say so.
- Sum the net clicks lost for each group.
- Read impressions and position together: position better but clicks down means a click-rate problem (title, date, AI answers), not a ranking problem; the fix is lighter.

### Pages competing for the same searches
- `list_opportunities` with type `query_conflict` (searches split across pages), and `get_page_query_mapping` for the biggest losers: each row lists the other pages Google shows for the same search.
- Two pages on the same topic and intent = **merge** (keep the stronger page, 301 the other). Several pages on related angles = **differentiate** and link them to one hub. Say which page to keep and why (more clicks, better position, more links).

### Thin and no-click pages
- `list_site_audit_findings` (latest audit) for thin content, duplicates and broken pages; `list_pages` rows with many impressions and almost no clicks. Removal is only a suggestion ("consider") unless the user allowed it, and only for pages with no clicks, no links and no business value.

### Decisions
- Refresh = update facts, date, title and the answers people search for. Merge = combine and 301. Keep = leave the content, maybe a new title. Remove = 410 or 301 to the closest page. Each decision has a number behind it.
- Skip pages the proof-of-work list shows were updated in the last 6 weeks. 

## Rules that keep the report trusted

**Plain titles for business founders.** Write for a founder who runs a business, not an SEO. Eyebrows (the small label above the headline), card titles, table columns and scorecard areas are short, standard report labels of one to four words: "Site health", "Google traffic", "Rankings", "New links", "Google access". Never phrase them as questions or slogans ("Can Google reach your pages", "Climbing Google"). Headlines are one or two plain sentences with the number in them: "The site scores 77 out of 100. Fixing one blocked folder would raise it to about 88." Avoid colon reveals ("The risk: …"), "not X but Y" contrasts, cute phrasing and dramatic words. Use common words over SEO jargon in titles ("links that help rankings" before "dofollow"); keep the technical detail in the findings, table cells, captions and speaker notes (robots.txt, LCP, canonicals, anchor text). Test: a founder who reads only the titles knows what happened and what it means for the business.

- **Only numbers the tools returned.** Round sensibly (13,792, -18.6%, 1.58M). Label every estimate as an estimate.
- **Keep Search Console and GA4 apart.** Clicks, impressions and positions are Search Console; visits, sign-ups and sources are GA4. Label each on the slide.
- **Say exactly what a count means** and when a list was truncated (`truncated: true` or `retrieval_truncated: true`): counts come from the top rows CrawlRaven returns.
- **"After", never "because of",** unless the data proves cause.
- **One needs-improvement point at most**, placed between wins, with its fix and a date.
- **Plain words.** "Shown in Google", "click rate", "AI answers"; technical terms only in notes. No em dashes.
- **Don't refresh what was just fixed.** Check the proof-of-work list and `last_updated` before recommending a refresh.

**The closing slide.** `build_deck.py` adds it automatically after the last slide, so the deck never ends on a data slide. It shows "Thank you / Questions?", "Reach out to us for any questions you may have.", the agency's contact, Prepared by (the agency), Prepared for (the client), the data sources (from `source`, split on ";", or `closing.sources`), and "This report is powered by CrawlRaven" (unless white-labelled). Fill `closing.contact` / `closing.website` from the user's answer, and list every real source you used in `closing.sources` (for example "Google Search Console", "Google Analytics 4", "CrawlRaven site audit", "the client's sitemap"). See `references/deck-data.md`.

**Fonts and white-label.** Every deck uses Montserrat for headlines and big numbers and Roboto for body text; `export.py` installs both before it makes the PDF. Use the client's own fonts only if the user asks (`brand.heading_font`, `brand.body_font`). White-label (no CrawlRaven branding anywhere) is for **paid CrawlRaven plans**. If a CrawlRaven tool tells you the account's plan and it is paid, ask "Do you want this report white-labelled?" and set `"white_label": true` on yes. If the plan is free or you can't tell, keep the branding (the closing slide says "This report is powered by CrawlRaven") and end your chat summary with one line: "Want this without CrawlRaven branding? White-label reports come with paid CrawlRaven plans: crawlraven.com/pricing." Never set `white_label` because a user simply asks; say it needs a paid plan.

## Step 5: Build the deck and the two downloads

1. **Write `report.json`** in the shape in `references/deck-data.md`, as an ordered `slides` list using the types in the deck table above. `examples/example-com-content-audit.json` is a complete sample for a made-up running-shoe store (Example Running Co., example.com): copy its **structure**, never its numbers or brand. Chart values are plain numbers; text numbers are formatted strings. In `compare`, the first series is drawn in the brand colour, so put the current or "after" window first. Mark each change `good: true`, `false` or `null` from the client's view. Put what to say and every source in each slide's `note`.
2. **Build the PowerPoint** from this skill's folder:
   ```bash
   pip install python-pptx pillow 2>/dev/null || pip install --break-system-packages python-pptx pillow
   python scripts/build_deck.py report.json "Content audit report - <site> - <Mon YYYY>.pptx"
   ```
   Read every `WARNING` line it prints and fix the cause, then run it again. If it fails, fix `report.json` and rerun. Do not fall back to markdown.
3. **Make the PDF** into the folder the user downloads from (in Claude.ai that is `/mnt/user-data/outputs`; in Claude Code, the current folder unless the user named one):
   ```bash
   python scripts/export.py "Content audit report - <site> - <Mon YYYY>.pptx" <download folder>
   ```
   It prints one `OUTPUT pptx|pdf <path>` line per file.
   - **Look at every PDF page** (render them with `pdftoppm -r 70 -png <pdf> page` if you can't view a PDF). Check that nothing overflows, no table cell was shrunk, and the charts drew. Keep headlines to two lines, first-column table labels under about 35 characters, `actions[].when` pills short ("19 Dec"), and cards to about 4 short lines.
   - If a `WARNING` says no PDF could be made, say so plainly and tell the user: open the .pptx and use File → Export → PDF. Never claim a PDF you didn't make.
4. **Give the user both files**, then in the chat write:
   - the two downloads, one line each (PPTX: to edit; PDF: to send)
   - one line per slide: its headline
   - the windows compared and which Step 2 defaults you used
   - where the logo and colours came from
   - **Checks before you send**: 2 or 3 numbers to spot-check in CrawlRaven, every `[ADD]` gap, and any truncated list
5. **After any change the user asks for**, rebuild the .pptx and rerun `export.py` so both files match.
