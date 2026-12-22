---
name: seo-site-migration-report
description: Build a client-ready site migration report (an editable PowerPoint .pptx plus a PDF) for a redesign, domain move, platform change or URL restructure, from live CrawlRaven data (Search Console before and after, lost and kept pages, GA4 visits and sign-ups, stored site audits, timeline notes) and free live checks (redirects, status codes, canonicals, robots.txt, sitemaps). Use when the user asks for a migration report, a post-migration check, a redesign impact report, "did the relaunch hurt SEO", "how did the domain move go" or a site launch review for a site connected to CrawlRaven. Shows the result, traffic around the change, pages before and after, the migration checks, one needs-improvement point and a recovery plan with dates. Always asks first which source proves the work done. Requires the CrawlRaven MCP connector and code execution.
license: Proprietary. Free to use with a CrawlRaven account.
metadata:
  author: CrawlRaven (Aditi Chaturvedi)
  version: 1.0.1
---

# CrawlRaven site migration report

**The reader** is a client who just changed their site and is nervous about Google. **What the agency owner wants:** to show plainly whether the change cost traffic, prove every URL still works (or show exactly which don't), credit the parts that grew, and give one needs-improvement point a dated fix.

**The deliverable is two downloadable files of the same deck**, plus a short summary in the chat:

| File | Made by | For |
|---|---|---|
| `<name>.pptx` | `scripts/build_deck.py` | Editing in PowerPoint or Keynote; charts stay editable |
| `<name>.pdf` | `scripts/export.py` | Sending to the client as is |

Every run ends with both files saved where the user can download them. Never hand back only markdown or slide text unless the user asks for text (then use `references/output-format.md`).

## The deck (6 slides plus the cover and the closing slide, light, in the client's brand)

| # | Slide (`type`) | What it shows |
|---|---|---|
| 0 | Cover | Client logo, "Site migration report", what changed, the windows before and after, "Prepared by <agency>" |
| 1 | **The result** (`statement` with tiles) | One sentence on the outcome, then 4 tiles: site clicks change, pages lost from Google, the most affected page, sign-ups |
| 2 | **Google clicks around the change** (`trend`) | Weekly clicks from about 6 weeks before to 6 weeks after, with the change dates in the label, and 3 KPIs |
| 3 | **Pages before and after** (`compare`) | Up to 6 pages, after vs before, with 3 takeaways |
| 4 | **Migration checks** (`table`) | Lost pages, old URLs and redirects, the key page status and canonical, robots.txt and sitemaps, positions, each with a status |
| 5 | **Needs improvement** (`setback`) | One problem with its fix and a date |
| 6 | **Recovery plan** (`actions`) | Up to 4 actions with reasons and dates |

Every slide has a **headline that states the takeaway as a full sentence**. A client who reads only the headlines should understand the result and what happens next.

## Step 1: Check the connector and find the site

1. You need the CrawlRaven tools (`list_websites`, `get_website_overview`, `get_search_performance`, `list_queries`, `list_pages`, `list_target_keywords`, `get_target_page_alignment`, `get_page_query_mapping`, `list_opportunities`, `list_annotations`, `get_analytics_summary`, `get_analytics_breakdown`, `get_generative_ai_performance`, `list_generative_ai_properties`, `list_site_audits`, `compare_site_audits`, `list_site_audit_findings`). If they are missing, stop and tell the user: "Connect CrawlRaven first: add `https://mcp.crawlraven.com/mcp` as a connector, then ask again." Never invent numbers.
2. Call `list_websites` and match the user's site by domain. If more than one could match, ask which.

## Step 2: Ask for what CrawlRaven doesn't know

**This step is a hard stop.** Send the questions below in ONE message, then end your turn and wait for the answer. Do not pull report data or build anything until the user replies. Never fill these in yourself, and never reuse values from the example file. Every question has a default, so "just build it" always works.

### The proof of work (ALWAYS ask, every run, first)

The work done is the list of changes that made up the migration (what moved, when, which URLs changed). It sets the dates and the URL list for the checks. Always ask where it should come from. This question is asked **even if the user already gave everything else**. The only exception: the user's request already names the source in words ("use the sitemap", "here's my log"). "Just build it" with no source named does **not** count; ask anyway.

> **Which source should I use as proof of the work done for this report?**
> 1. **This repo**: only when you are running inside a git repository (for example in Claude Code). Name it: "This repo (`<repo name>`): I'll read the commits to the content folder."
> 2. **Another GitHub repo**: tell me the repo, the folder the content lives in, and how a file maps to a live URL (for example `content/blog/<slug>.mdx` is `/blog/<slug>`).
> 3. **The sitemap** (suggested default): I'll pick what went live in the report window from <site>'s sitemap and show you the list to confirm.
> 4. **Another source**: a log you keep (Google Sheet, Excel or CSV file, Notion or Airtable page, dashboard). Send the link or the file.
> 5. **Several of these**: name them and I'll merge them without duplicates.

Leave option 1 out when you are not inside a git repository. Mark the sitemap as the suggested default if the user has no preference.

### The other inputs (in the same message, after the proof-of-work question)

- **What changed and when** (required for this report): "What changed (redesign, new domain, new platform, new URLs) and on which dates did it go live? Default: I'll look for the change in CrawlRaven notes and archived copies of the homepage, and show you what I find to confirm."
- **Old domain or URL list**: "If the domain or URLs changed, what was the old domain, or do you have a list of old URLs (a sheet or the old sitemap)? Default: I'll use the pages Google showed in the 4 weeks before the change." 
- **Windows**: "Default: the 4 weeks before the change and the 4 weeks after it ends, skipping the rollout days." 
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

### The windows
- Before = the 28 days before the change started; after = 28 days starting the day after it ended (or the latest 28 complete days if the change is recent; say how many days after the change the data covers). Skip the rollout days.

### Before and after
- `get_website_overview` for each window (call each with its own `start`/`end`): clicks, impressions, CTR, position.
- `get_search_performance` in windows of 31 days or less covering about 6 weeks either side; sum daily rows into 7-day weeks for the trend.
- `list_pages` for each window with `search` on the site URL; match pages by URL. For a domain move, query both the old and the new website in CrawlRaven if both are connected.
- `list_pages` for the after window with `trend: "lost"`: pages that had clicks before and none after. This is the key safety number.
- GA4: `get_analytics_summary` for each window (all sources and `source_medium: "organic"`), and with `landing_page` for the key pages (the homepage after a redesign).
- `list_annotations` covering both windows for Google updates, so the report doesn't blame the migration for an update (or the reverse).

### Migration checks (free, live)
- For each old URL (from the user's list, the old sitemap, or the top pages in the before window): `curl -sIL -o /dev/null -w "%{http_code} %{num_redirects} %{url_effective}"`. Good = one 301 hop to the matching page, which returns 200. Flag chains, 302s, 404s and redirects to the homepage.
- The key new pages: status 200, `<link rel="canonical">` pointing at themselves, no `noindex`.
- `robots.txt` allows public pages and lists the new sitemaps; the old domain (if any) still serves its redirects.
- Stored audits: `list_site_audits`; if one finished before and one after, `compare_site_audits` with `baseline_run_id` = the before audit and `list_site_audit_findings` with `change: "new"` for new critical findings. If only one audit exists, say there is no before count.

### The problem and the plan
- The needs-improvement point is the page or metric that lost most (often the redesigned page itself, or a set of URLs without redirects). The fix names the page, the change and a date. Add "Log every release as a CrawlRaven note" to the plan. 

## Rules that keep the report trusted

**Plain titles for business founders.** Write for a founder who runs a business, not an SEO. Eyebrows (the small label above the headline), card titles, table columns and scorecard areas are short, standard report labels of one to four words: "Site health", "Google traffic", "Rankings", "New links", "Google access". Never phrase them as questions or slogans ("Can Google reach your pages", "Climbing Google"). Headlines are one or two plain sentences with the number in them: "The site scores 77 out of 100. Fixing one blocked folder would raise it to about 88." Avoid colon reveals ("The risk: …"), "not X but Y" contrasts, cute phrasing and dramatic words. Use common words over SEO jargon in titles ("links that help rankings" before "dofollow"); keep the technical detail in the findings, table cells, captions and speaker notes (robots.txt, LCP, canonicals, anchor text). Test: a founder who reads only the titles knows what happened and what it means for the business.

- **Only numbers the tools returned.** Round sensibly (13,792, -18.6%, 1.58M). Label every estimate as an estimate.
- **Keep Search Console and GA4 apart.** Clicks, impressions and positions are Search Console; visits, sign-ups and sources are GA4. Label each on the slide.
- **Say exactly what a count means** and when a list was truncated (`truncated: true` or `retrieval_truncated: true`): counts come from the top rows CrawlRaven returns.
- **"After", never "because of",** unless the data proves cause.
- **One needs-improvement point at most**, placed between wins, with its fix and a date.
- **Plain words.** "Shown in Google", "click rate", "AI answers"; technical terms only in notes. No em dashes.
- **Separate the migration from Google updates.** If an update ran in the after window, say so next to any drop.

**The closing slide.** `build_deck.py` adds it automatically after the last slide, so the deck never ends on a data slide. It shows "Thank you / Questions?", "Reach out to us for any questions you may have.", the agency's contact, Prepared by (the agency), Prepared for (the client), the data sources (from `source`, split on ";", or `closing.sources`), and "This report is powered by CrawlRaven" (unless white-labelled). Fill `closing.contact` / `closing.website` from the user's answer, and list every real source you used in `closing.sources` (for example "Google Search Console", "Google Analytics 4", "CrawlRaven site audit", "the client's sitemap"). See `references/deck-data.md`.

**Fonts and white-label.** Every deck uses Montserrat for headlines and big numbers and Roboto for body text; `export.py` installs both before it makes the PDF. Use the client's own fonts only if the user asks (`brand.heading_font`, `brand.body_font`). White-label (no CrawlRaven branding anywhere) is for **paid CrawlRaven plans**. If a CrawlRaven tool tells you the account's plan and it is paid, ask "Do you want this report white-labelled?" and set `"white_label": true` on yes. If the plan is free or you can't tell, keep the branding (the closing slide says "This report is powered by CrawlRaven") and end your chat summary with one line: "Want this without CrawlRaven branding? White-label reports come with paid CrawlRaven plans: crawlraven.com/pricing." Never set `white_label` because a user simply asks; say it needs a paid plan.

## Step 5: Build the deck and the two downloads

1. **Write `report.json`** in the shape in `references/deck-data.md`, as an ordered `slides` list using the types in the deck table above. `examples/example-com-site-migration.json` is a complete sample for a made-up running-shoe store (Example Running Co., example.com): copy its **structure**, never its numbers or brand. Chart values are plain numbers; text numbers are formatted strings. In `compare`, the first series is drawn in the brand colour, so put the current or "after" window first. Mark each change `good: true`, `false` or `null` from the client's view. Put what to say and every source in each slide's `note`.
2. **Build the PowerPoint** from this skill's folder:
   ```bash
   pip install python-pptx pillow 2>/dev/null || pip install --break-system-packages python-pptx pillow
   python scripts/build_deck.py report.json "Site migration report - <site> - <Mon YYYY>.pptx"
   ```
   Read every `WARNING` line it prints and fix the cause, then run it again. If it fails, fix `report.json` and rerun. Do not fall back to markdown.
3. **Make the PDF** into the folder the user downloads from (in Claude.ai that is `/mnt/user-data/outputs`; in Claude Code, the current folder unless the user named one):
   ```bash
   python scripts/export.py "Site migration report - <site> - <Mon YYYY>.pptx" <download folder>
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
