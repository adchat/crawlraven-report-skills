---
name: seo-month-1-strategy
description: Build the month-1 SEO strategy deck for a new client, as an editable PowerPoint (.pptx) and a PDF, from live CrawlRaven data (Search Console, GA4, site audit, opportunities, target keywords) plus free public checks. Use at the end of the first month of a new SEO engagement, or when the user asks for a month-1 report, onboarding report, baseline report, kickoff strategy deck or "what we found and what we'll do" for a client connected to CrawlRaven. Delivers a 9-slide deck in the client's brand: the baseline they will be measured on, what the audit found, the strategy pillars, target searches, a 3-month roadmap, the work done in month 1 (proof of work), how success will be measured, and next month. Always asks first which source proves the work done (this repo, another GitHub repo, the sitemap or a log). Requires the CrawlRaven MCP connector and code execution.
license: Proprietary. Free to use with a CrawlRaven account.
metadata:
  author: CrawlRaven (Aditi Chaturvedi)
  version: 1.3.2
---

# CrawlRaven month-1 SEO strategy

You build the report an agency sends a new client at the end of the first month. The reader is the **new client**, who signed recently and is still deciding how much to trust the agency. Their question is: **"Do these people understand my site, what exactly will they do, and how will I know it's working?"**

The agency owner's objective is to **set expectations and lock in trust**: here is the baseline you'll be measured on, what we found, the plan, and what we already did. Every slide headline is a full-sentence takeaway that serves that objective. A client who reads only the headlines should know where they start, what is wrong, what happens over 3 months, and what was already done.

Tone rules for this report:
- The baseline is neutral and exact. If month 1 went down (a Google update, a seasonal dip), say it on the baseline slide with its cause; never hide it.
- Findings are framed as the reason for the plan, not as bad news.
- Targets are agreed with the client. If the user gave no goal, the target column says `[ADD]`.

**Before you build anything, ask the user where the proof of work comes from (Step 2).** Never skip that question, even when the request already gives the start date, goal and agency.

**The deliverable is two downloadable files of the same deck**, plus a short summary in the chat:

| File | Made by | For |
|---|---|---|
| `<name>.pptx` | `scripts/build_deck.py` | Editing in PowerPoint or Keynote; charts stay editable |
| `<name>.pdf` | `scripts/export.py` | Sending to the client as is |

Every run ends with both files saved where the user can download them. Never hand back only markdown or slide text unless the user asks for text.

## The deck (9 slides, light, in the client's brand)

| # | Slide | Type | What it shows |
|---|---|---|---|
| 0 | Cover | cover | Client logo, "Your baseline and the plan", month 1 dates and baseline month, "Prepared by <agency>" |
| 1 | **Where you start** | `tiles` | 4 baseline numbers from the month before the start: clicks, views, click rate and position, sign-ups (key events). Month 1's own numbers in the `sub` lines |
| 2 | **Site health** | `scorecard` | Overall score out of 100 and 6 scored areas from the audit, Search Console, GA4 and public checks |
| 3 | **The strategy** | `cards` | 3 or 4 pillars, each with a big number from the findings and 2 or 3 short lines |
| 4 | **Target searches** | `table` | Up to 7 searches: Google views, position now, the page that should rank |
| 5 | **3-month roadmap** | `timeline` | 3 months, each with a title and 4 or 5 short items |
| 6 | **What we did this month** | `work` | Proof of work: 2 stats and up to 4 items with their results since |
| 7 | **How we'll measure success** | `table` | Up to 6 measures: baseline, month 1, target (the goal) and where each comes from |
| 8 | **Next month** | `actions` | Up to 4 actions, each with its reason (a number) and a date |

## Step 1: Check the connector and find the site

1. You need the CrawlRaven tools (`list_websites`, `get_website_overview`, `get_search_performance`, `list_queries`, `list_pages`, `get_page_query_mapping`, `list_site_audits`, `get_site_audit`, `list_site_audit_findings`, `compare_site_audits`, `list_opportunities`, `get_prioritized_seo_plan`, `get_generative_ai_performance`, `list_annotations`, `list_target_keywords`, `get_target_page_alignment`, `get_analytics_summary`, `get_analytics_breakdown`). If they are missing, stop and tell the user: "Connect CrawlRaven first: add `https://mcp.crawlraven.com/mcp` as a connector, then ask again." Never invent numbers.
2. Call `list_websites` and match the user's site by domain. If more than one could match, ask which.

## Step 2: Ask for what CrawlRaven doesn't know

**This step is a hard stop.** Send the questions below in ONE message, then end your turn and wait for the answer. Do not pull data, fetch the sitemap or build anything until the user replies. Never fill these in yourself, and never reuse values from the example file. Every question except the proof of work has a default, so "just build it" works once the proof-of-work source is named.

### The proof of work (ALWAYS ask, every run, first)

The "What we did this month" slide is the agency's proof of work, so you always ask where it should come from. This question is asked **even if the user already gave the start date, goal and agency**, and even if a repo or sitemap is obvious to you. The only exception: the user's request already names the source in words ("use the sitemap", "take it from this repo", "here's my log"). "Just build it" with no source named does **not** count; ask anyway.

Ask it as a numbered choice, with these options in this order:

> **Which source should I use as proof of the work done this month?**
> 1. **This repo**: only when you are running inside a git repository (for example in Claude Code). Name it: "This repo (`<repo name>`): I'll read the commits to the content folder."
> 2. **Another GitHub repo**: tell me the repo, the folder the content lives in, and how a file maps to a live URL (for example `content/blog/<slug>.mdx` is `/blog/<slug>`).
> 3. **The sitemap**: I'll pick what went live this month from <site>'s sitemap and show you the list to confirm.
> 4. **Another source**: a log you keep (Google Sheet, Excel or CSV file, Notion or Airtable page, dashboard). Send the link or the file.
> 5. **Several of these**: name them and I'll merge them without duplicates.

Leave option 1 out when you are not inside a git repository. Mark the sitemap as the suggested default if the user has no preference.

### The other inputs (ask only for what's missing, in the same message, after the proof of work)

- **Engagement start date.** *Default: the 1st of the month before the current one.* Month 1 runs from the start date for one calendar month; the **baseline** is the calendar month before the start date.
- **Goal**: a number and a date for the target column (example: 1,000 clicks a month by May 2027). *Default: none; the target column shows `[ADD: target]` and you say so in the chat.*
- **Agency name** for the cover ("Prepared by …"). *Default: left off.*
- **Agency contact** for the closing slide (an email, phone or booking link, and the website). Default: none; the closing slide still thanks them and invites questions.
- **Target searches**: the searches the client cares most about. *Default: CrawlRaven's target keywords if any have a planned page, else the searches with the most Google views where the site sits at position 4 to 50.*
- **Paid SEO data**: do you have Ahrefs, Semrush or DataForSEO (export or connector) for search volume? *Default: no; the table shows Google views from Search Console and says volume needs a keyword tool.*
- **Brand override** (optional): "I'll take the logo and colours from <site>. Send a logo file or hex colours if you want different ones." *Default: from the site.*

Put the proof-of-work question **first** in the message, then the others. If the user answers the other questions but not the proof-of-work one, ask it again on its own. If they reply "you choose" or "whatever is easiest", use the sitemap and say so.


**The closing slide.** `build_deck.py` adds it automatically after the last slide, so the deck never ends on a data slide. It shows "Thank you / Questions?", "Reach out to us for any questions you may have.", the agency's contact, Prepared by (the agency), Prepared for (the client), the data sources (from `source`, split on ";", or `closing.sources`), and "This report is powered by CrawlRaven" (unless white-labelled). Fill `closing.contact` / `closing.website` from the user's answer, and list every real source you used in `closing.sources` (for example "Google Search Console", "Google Analytics 4", "CrawlRaven site audit", "the client's sitemap"). See `references/deck-data.md`.

**Fonts and white-label.** Every deck uses Montserrat for headlines and big numbers and Roboto for body text; `export.py` installs both before it makes the PDF. Use the client's own fonts only if the user asks (`brand.heading_font`, `brand.body_font`). White-label (no CrawlRaven branding anywhere) is for **paid CrawlRaven plans**. If a CrawlRaven tool tells you the account's plan and it is paid, ask "Do you want this report white-labelled?" and set `"white_label": true` on yes. If the plan is free or you can't tell, keep the branding (the closing slide says "This report is powered by CrawlRaven") and end your chat summary with one line: "Want this without CrawlRaven branding? White-label reports come with paid CrawlRaven plans: crawlraven.com/pricing." Never set `white_label` because a user simply asks; say it needs a paid plan.

## Step 2b: Build the list of published work

Use the source the user chose. Whatever the source, also read `list_annotations` (`days: 45`, manual notes dated in the window) and merge those notes in, without duplicates. Keep only work dated inside the reporting window. Each item needs a date, a title, a page URL, and whether it is **New** or **Updated**.

**From a log (sheet, Excel, Notion, Airtable, dashboard).**
- A Google Sheet link: read it through a connector if one is connected, else fetch `https://docs.google.com/spreadsheets/d/<id>/export?format=csv&gid=<gid>` (works only if the sheet is shared "anyone with the link"). An uploaded `.xlsx` or `.csv`: read it in code execution (`pandas.read_excel` or `read_csv`).
- Find the date, title or URL, and type columns by their headers. If the columns aren't clear, show the first 3 rows and ask which column is which. Never guess a date.
- If the link can't be opened (sign-in wall, private dashboard), say so plainly and ask for an export or the sitemap fallback. Never pretend you read it.

**From a GitHub repo (this repo or another one).**
- Running inside the repo (option 1): use `git log --since=<start> --until=<end> --name-status -- <content folder>` and work out the content folder and URL rule from the code (routes, `next.config`, content collections); confirm the rule with the user in the review list. Otherwise use the GitHub connector if it is connected; for a public repo, the API works without one: `https://api.github.com/repos/<owner>/<repo>/commits?path=<folder>&since=<start>T00:00:00Z&until=<end>T23:59:59Z&per_page=100`, then each commit's files (`/commits/<sha>`).
- A file **added** in the window is New. A file **modified** in the window (more than a typo: skip commits that change under about 5 lines) is Updated. The date is the commit date on the default branch. Map each file path to its live URL with the rule the user gave, and check a couple of URLs open.
- Ignore files outside the content folder (code, config, images on their own).

**From the sitemap (the default).**
1. Read **every** `Sitemap:` line in `/robots.txt` (sites often list one per section), plus `<site>/sitemap.xml`, and follow sitemap index files to every child sitemap.
2. **Don't trust `lastmod` on its own.** Many sites stamp URLs with the build or data-refresh date. Judge each sitemap file separately: if more than half its URLs share one `lastmod` day, ignore `lastmod` for that file.
3. Candidates are sitemap URLs that either (a) have a usable `lastmod` inside the window, or (b) appear in `list_pages` for this period with impressions now and **no impressions the period before** (new to Google this month).
4. For each candidate (up to about 40, most impressions first), fetch the page and read its own dates: JSON-LD `datePublished` / `dateModified`, `article:published_time` / `article:modified_time`, or a visible "Published" / "Updated" date. A `datePublished` in the window is **New**; an older `datePublished` with a `dateModified` in the window is **Updated**. A page with no date of its own that is new to Google this month is listed as **New** with the label "first seen in Google <date>" and no publish date.
5. Drop anything you can't date by one of these rules. Never use `lastmod` as the published date on the slide.
6. **Programmatic sections.** When one folder has dozens of candidates (generated channel, location or template pages), don't list them one by one and don't trust their page dates, which often reset when the data refreshes. Report the folder as one grouped item, counting only its pages with no impressions the period before ("48 new channel pages started showing in Google"), and ask the user in the review step whether they count as this month's work.

**Show the list before you build** when it came from the sitemap, this repo or another GitHub repo: a numbered list of date, title, URL, New/Updated, and how each was found. Ask: "Is this what you shipped this month? Add, remove or rename anything, or say go." When the user gave a log, build straight away and show the list in the chat afterwards.

**Pick what goes on the slide.** The slide fits 4 items. The first stat is the total ("12 pages published or updated"). Choose the 4 with the best results since (clicks, impressions, position from `list_pages`), and put the rest in the slide's `note` and in the chat, so nothing the agency did is lost.

The month-1 report has two kinds of work: the **audit and setup** (the CrawlRaven site audit from `list_site_audits` dated in month 1, GA4 or Search Console connected, tracking set up from `list_annotations`) and **content published or updated**. The first stat is the content total ("29 pages published in November: 9 articles and 20 answers"), the second is the audit ("489 pages checked in the full technical audit on 11 Nov"). The audit goes in the item list as its own row when it falls in month 1.

## Step 3: Get the brand from the site

Use the client's own look unless the user gave an override.

1. Fetch the homepage HTML (web fetch, or `curl -sL` in code execution).
2. **Logo**, in this order: an `<img>` or inline `<svg>` in the header whose `src`, `alt`, `class` or `id` contains "logo"; then `<link rel="apple-touch-icon">`; then the largest `<link rel="icon">`. On Next.js sites the header `<img>` often points at `/_next/image?url=%2Flogo.png…`: decode the `url` parameter and download `/logo.png` directly. Save it next to `report.json`. The builder takes PNG or JPG (WebP is converted). SVG works only if `cairosvg` is installed; otherwise use the PNG icon. If no image can be downloaded, leave `logo` out and the client name appears as text.
3. **Colours**: `primary` is the main button or link colour (CSS variables like `--primary`, `--brand` or `--accent`, the call-to-action button's `background`, or `<meta name="theme-color">`). `secondary` is a second brand colour if there is one. Ignore black, white and greys. The builder darkens a colour that is too light for white text.
4. **Font**: not needed. Decks always use Montserrat (headlines) and Roboto (body) unless the user asks for the client's fonts.
5. Record where each came from in `brand.source`, and say it in the chat.

## Step 4: Gather the data

**Windows.** Month 1 = the start date to one calendar month later (for a 1 Nov start: 1 to 30 Nov). Baseline = the calendar month before (1 to 31 Oct). Call `get_website_overview` with `start`/`end` for each. Results for work published in month 1 run from the publish date to the latest complete date (`latest_complete_date` in any response). List tools return pages of rows: follow `next_cursor` up to about 400 rows. Large responses can come back without readable rows; keep `limit` small (25 or less for audits and plans) and page.

| Slide | Calls | How to choose |
|---|---|---|
| Where you start | `get_website_overview` for the baseline month and for month 1; `list_queries` for the baseline month with `search: "<brand name>"`; `get_analytics_summary` for both months; `get_analytics_breakdown` `dimension: "source_medium"` | Tiles: baseline clicks (sub: how many were searches for the brand name, and month 1's clicks with the cause if it fell), baseline views (sub: month 1's), click rate and average position, key events from organic search. If GA4 isn't linked, or has no data in the baseline month, or records 0 key events, say exactly that ("GA4 connected 28 Nov with no key events set up"); it becomes a finding |
| What we found | `list_site_audits` (the audit closest to the start), `list_site_audit_findings` with `severity: "critical"`, then `"warning"` (small `limit`); `list_opportunities` (counts and the top rows); `get_generative_ai_performance` for both months; `list_annotations` `days: 60` for Google updates; public checks: robots.txt, sitemap, a 120-page sample (titles, descriptions, canonicals, robots meta, JSON-LD), PageSpeed Insights mobile (`https://www.googleapis.com/pagespeedonline/v5/runPagespeed?url=<url>&strategy=mobile`; if the keyless quota is used up, add a free API key or run `npx lighthouse <url> --form-factor=mobile` locally) | 6 areas, each scored 0 to 100 with `references/scoring.md` and a number in the finding: Google access, titles and overlapping pages (from `query_conflict` opportunities), sign-up tracking, mobile speed, structured data, AI search. List the deductions in the `note`; never letter grades. Recheck any broken link or 404 live before you report it. On Next.js and similar sites, check that robots.txt doesn't block the build folder (`/_next/`) |
| The strategy | The findings, plus `get_prioritized_seo_plan` (`preset: "traffic_growth"`, small `limit`) to confirm the order | 3 or 4 pillars. Each card: a `big` number from the findings, a short title, 2 or 3 lines. Usual pillars: fix the foundations, own the searches split across pages, climb from positions 4 to 20, measure sign-ups |
| Target searches | `list_target_keywords` (if they have planned pages), `get_target_page_alignment`; `list_queries` for month 1 with `search` filters; `list_queries` with `page` to find which page each search lands on; `get_page_query_mapping` for pages that share searches | Up to 7 rows: search, Google views in month 1, average position now (status bad above 20, warn 11 to 20, good 1 to 10), the page that should rank. Views are impressions, not search volume; the caption says so and adds `[ADD: volume]` unless the user has a keyword tool |
| 3-month roadmap | The pillars and the action dates | Months 2 to 4 (the month after month 1 first). Each phase under about 150 characters of items so the text stays large |
| What we did this month | The list from Step 2b; `list_site_audits`; `list_pages` with `start` = publish date and `end` = latest complete date, `search` per page | Each item: date, title, page, result since (views and position, or "Too new to judge" for pages published in the last few days). Group many small pages into one row ("20 Search Console answers") |
| How we'll measure success | The baseline and month-1 numbers above; the goal from Step 2 | Up to 6 rows: clicks, views, the strategy's key search group, sign-ups (key events), speed, AI-feature clicks. Month 1 cells use `status` good/bad when they moved. Target column: the user's goal, else `[ADD: target]`; mark example values "(example)" |
| Next month | `list_opportunities`, the roadmap | Up to 4 actions, each a plain line with its reason (a number) and a date. The fastest, highest-impact fix is action 1 |

## Rules that keep the report trusted

**Plain titles for business founders.** Write for a founder who runs a business, not an SEO. Eyebrows (the small label above the headline), card titles, table columns and scorecard areas are short, standard report labels of one to four words: "Site health", "Google traffic", "Rankings", "New links", "Google access". Never phrase them as questions or slogans ("Can Google reach your pages", "Climbing Google"). Headlines are one or two plain sentences with the number in them: "The site scores 77 out of 100. Fixing one blocked folder would raise it to about 88." Avoid colon reveals ("The risk: …"), "not X but Y" contrasts, cute phrasing and dramatic words. Use common words over SEO jargon in titles ("links that help rankings" before "dofollow"); keep the technical detail in the findings, table cells, captions and speaker notes (robots.txt, LCP, canonicals, anchor text). Test: a founder who reads only the titles knows what happened and what it means for the business.

- **Only numbers the tools returned or checks you ran**, each with its window or date. Round sensibly (243,833; 0.17%).
- **The baseline never moves.** Once set, it is the month before the start date, in every later report.
- **Show month 1 honestly.** If clicks fell, the baseline slide says so with the evidence (a Google update from `list_annotations`, seasonality). "After", never "because of".
- **Say exactly what a count means.** "103 of 120 sampled", "no impressions the month before", "views (impressions), not search volume".
- **No invented work.** Every item on the work slide traces to the user's log, a commit, a CrawlRaven note or audit, or a date on the page itself. If nothing turns up, say so and add `[ADD: work completed]`.
- **Keep Search Console and GA4 apart.** GA4 can say a page brought a key event; it can't say which search brought the visitor.
- **Targets are the client's.** Never invent a goal; use `[ADD: target]` or values the user gave, and mark example values.
- Plain words the client would use: "views" for impressions, "sign-ups" for key events, "the main content shows at 4.4s" for LCP. No em dashes.

## Step 5: Build the deck and the two downloads

1. **Write `report.json`** in the shape in `references/deck-data.md`: a top-level block (`client`, `site`, `report_title: "Month 1 SEO strategy"`, `cover_title: "Your baseline and the plan"`, `period` with month 1's dates, `cover_subtitle` naming month 1 and the baseline month, `agency`, `source`, `footer`, `brand`) and an ordered `slides` list using the types in the deck table above. `examples/example-com-month-1.json` is a complete sample for a made-up running-shoe store (Example Running Co., example.com): copy its **structure**, never its numbers, goal or brand. Tile numbers are formatted strings; chart values are plain numbers. Put what to say, the windows and the sources in each slide's `note`.
2. **Build the PowerPoint** from this skill's folder:
   ```bash
   pip install python-pptx pillow 2>/dev/null || pip install --break-system-packages python-pptx pillow
   python scripts/build_deck.py report.json "Month 1 SEO strategy - <site> - <Mon YYYY>.pptx"
   ```
   Read every `WARNING` line it prints and fix the cause, then run it again. If it fails, fix `report.json` and rerun. Do not fall back to markdown.
3. **Make the PDF** into the folder the user downloads from (in Claude.ai that is `/mnt/user-data/outputs`; in Claude Code, the current folder unless the user named one):
   ```bash
   python scripts/export.py "Month 1 SEO strategy - <site> - <Mon YYYY>.pptx" <download folder>
   ```
   It prints one `OUTPUT pptx|pdf <path>` line per file.
   - **Look at every PDF page** (render pages to images with `pdftoppm -r 80 -png` if you can't view a PDF). Check that nothing overflows or overlaps (a card title running to 3 lines, a table caption touching the last row, a long date wrapping), that the charts drew, and that no slide is mostly empty. If a page is broken, fix `report.json` (shorter text, fewer rows) and rebuild both files.
   - If a `WARNING` says no PDF could be made, say so plainly and tell the user to open the .pptx and use File → Export → PDF. Never claim a PDF you didn't make.
4. **Give the user both files**, then in the chat write:
   - the two downloads, one line each (PPTX: to edit; PDF: to send)
   - one line per slide: its headline
   - where the logo and colours came from
   - the **full work list** if it had more than the 4 items on the slide
   - **Checks before you send**: 2 or 3 numbers to spot-check in CrawlRaven (the baseline clicks, a target search's position), every `[ADD]` gap, any truncated list, the defaults you used (start date, goal, agency), and "Reply with changes to the work list and I'll rebuild" when the list came from the sitemap and the user didn't review it
5. **After any change the user asks for**, rebuild the .pptx and rerun `export.py` so both files match.

`references/output-format.md` has the same report as plain text, for users who ask for text instead of a deck.
