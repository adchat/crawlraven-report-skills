---
name: seo-small-business-report
description: Build a plain-language monthly website report for a small or local business owner (an editable PowerPoint .pptx plus a PDF) from live CrawlRaven data (Search Console, GA4 key events such as calls and forms, work notes), with an optional Google Business Profile insights export. Use when the user asks for a small business SEO report, a local SEO report, a report for a shop, clinic, trade or restaurant owner, a "simple" or "no jargon" monthly report, or "show the owner the phone is ringing". Six slides after the cover, zero SEO jargon, in the client's brand. Always asks first which source proves the work done (this repo, another GitHub repo, the sitemap or a log). Requires the CrawlRaven MCP connector and code execution.
license: Proprietary. Free to use with a CrawlRaven account.
metadata:
  author: CrawlRaven (Aditi Chaturvedi)
  version: 1.3.2
---

# CrawlRaven small business report

**The reader** is the owner of a small or local business: a plumber, a dentist, a café, a two-person agency. They are not technical, they read the report on their phone between jobs, and they have never heard of "impressions" or "CTR".

**Their question** is: **"Is the website bringing me customers, and is the money I pay you worth it?"** In practice: is the phone ringing, are forms coming in, are people asking for directions.

**The agency owner's objective** is to keep the client by showing, in the owner's own words, that people find the business on Google, that some of them call or write, and that the agency is doing the work. No jargon at all: if a word needs explaining, use a different word.

**Before you build anything, ask the user where the proof of work comes from (Step 2).** Never skip that question.

**The deliverable is two downloadable files of the same deck**, plus a short chat summary:

| File | Made by | For |
|---|---|---|
| `<name>.pptx` | `scripts/build_deck.py` | Editing in PowerPoint or Keynote; charts stay editable |
| `<name>.pdf` | `scripts/export.py` | Sending to the owner as is (WhatsApp, email) |

Every run ends with both files saved where the user can download them. Never hand back only markdown or slide text unless the user asks for text.

## The deck (cover + 6 slides, never more)

| # | Slide | Type | What it shows |
|---|---|---|---|
| 0 | Cover | cover | Logo, month, business name, dates, "Prepared by <agency>" |
| 1 | **How many people found you** | `tiles` | Up to 4 big numbers: visits from Google, times the business showed up in Google, the busiest page or search, and leads if GA4 or a Google Business Profile export has them |
| 2 | **Searches that found you** | `table` | The searches that brought visits, local ones first ("near me", town names, "open now", service + place), with visits, times shown and "Page 1" style positions |
| 3 | **Leads** | `tiles` or `cards` | Calls, forms, bookings, direction requests (GA4 key events; Google Business Profile export if given). If there is no lead data, say so plainly and give the fix with a date |
| 4 | **Top pages people visited** | `bars` | Before/now visits from Google for the top 5 pages, in plain page names |
| 5 | **What we did** | `work` | The work done this month (proof of work), up to 4 items with what each did since |
| 6 | **What's next** | `actions` | Up to 3 actions, each with a plain reason and a date |

Every slide has a **headline that states the takeaway as a full sentence** in words the owner uses. An owner who reads only the headlines should know whether the website brought customers this month.

**Words to use.** Visits (not clicks or sessions), times you showed up in Google (not impressions), where you appear: "Page 1", "3rd result" (not position 3.2), people who called / sent a form / asked for directions (not key events or conversions), your Google listing (not GBP). Never write SERP, CTR, impressions, sessions, key events, organic, schema, indexing, crawl, backlinks, domain rating or core update on a slide. Speaker notes may use technical terms.

## Step 1: Check the connector and find the site

1. You need the CrawlRaven tools (`list_websites`, `get_website_overview`, `get_search_performance`, `list_queries`, `list_pages`, `get_page_query_mapping`, `list_target_keywords`, `get_target_page_alignment`, `list_annotations`, `get_analytics_summary`, `get_analytics_breakdown`). If they are missing, stop and tell the user: "Connect CrawlRaven first: add `https://mcp.crawlraven.com/mcp` as a connector, then ask again." Never invent numbers.
2. Call `list_websites` and match the user's site by domain. If more than one could match, ask which.
3. Call `get_analytics_summary` (no window) once to learn whether GA4 is linked (`linked`). You need this to word the leads question in Step 2.

## Step 2: Ask for what CrawlRaven doesn't know

**This step is a hard stop.** Send the questions below in ONE message, then end your turn and wait for the answer. Do not pull data, fetch the sitemap or build anything until the user replies. Never fill these in yourself, and never reuse values from the example file. Every question has a default, so "just build it" always works.

### 1. The proof of work (ALWAYS ask, every run, and ask it first)

The "What we did" slide is the agency's proof of work, so you always ask where it should come from. This question is asked **even if the user already gave the other answers**, and even if a repo or sitemap is obvious to you. The only exception: the user's request already names the source in words ("use the sitemap", "take it from this repo", "here's my log"). "Just build it" with no source named does **not** count; ask anyway.

> **Which source should I use as proof of the work done this month?**
> 1. **This repo**: only when you are running inside a git repository (for example in Claude Code). Name it: "This repo (`<repo name>`): I'll read the commits to the content folder."
> 2. **Another GitHub repo**: tell me the repo, the folder the content lives in, and how a file maps to a live URL (for example `content/blog/<slug>.mdx` is `/blog/<slug>`).
> 3. **The sitemap** (default): I'll pick what went live this month from <site>'s sitemap and show you the list to confirm.
> 4. **Another source**: a log you keep (Google Sheet, Excel or CSV file, Notion or Airtable page, dashboard). Send the link or the file.
> 5. **Several of these**: name them and I'll merge them without duplicates.

Leave option 1 out when you are not inside a git repository. If they reply "you choose" or "whatever is easiest", use the sitemap and say so.

### 2. The other questions (same message, each with its default)

- **Google Business Profile insights** (optional): "Do you have the Google Business Profile export for this month (calls, direction requests, website clicks from the Google listing)? Send the CSV or a screenshot of the Performance page." **Default: without it.** Leads then come from GA4 only.
- **Leads in GA4**: if GA4 is linked: "Which GA4 events are a lead for this business (for example `phone_click`, `form_submit`, `generate_lead`, `book_appointment`)? I'll count the ones marked as key events." **Default: every key event, grouped into calls, forms and bookings by name.** If GA4 is not linked: "Google Analytics isn't linked in CrawlRaven, so I can't count calls or forms. Link it, or I'll build with Search Console only and say so on the slide." **Default: Search Console only, said on the slide.**
- **Where the business works** (for the local searches): "Which towns, areas or postcodes do you serve?" **Default: the address and areas on the site's contact or footer section**; if none, look only for "near me", "open now" and "nearby".
- **Agency name** for the cover ("Prepared by …"). **Default: none**, the line is left off.
- **Agency contact** for the closing slide (an email, phone or booking link, and the website). Default: none; the closing slide still thanks them and invites questions.
- **Brand override**: "I'll take the logo and colours from <site>. Send a logo file or hex colours if you want different ones." **Default: from the site.**

Put the proof-of-work question **first**, then the others. If the user answers the others but not the proof-of-work one, ask it again on its own.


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

For a small business, also count work that is not a page (a new Google Business Profile post, new photos, a fixed contact form) only when it comes from the user's log or a CrawlRaven note. Never infer it.

## Step 3: Get the brand from the site

Use the client's own look unless the user gave an override.

1. Fetch the homepage HTML (web fetch, or `curl -sL` in code execution).
2. **Logo**, in this order: an `<img>` or inline `<svg>` in the header whose `src`, `alt`, `class` or `id` contains "logo"; then `<link rel="apple-touch-icon">`; then the largest `<link rel="icon">`. Save it next to `report.json`. The builder takes PNG or JPG (WebP is converted). SVG works only if `cairosvg` is installed (`pip install cairosvg`); otherwise use the PNG icon. If no image can be downloaded, leave `logo` out and the client name appears as text.
3. **Colours**: `primary` is the main button or link colour (CSS variables like `--primary`, `--brand` or `--accent`, the call-to-action button's `background`, or `<meta name="theme-color">`). `secondary` is a second brand colour if there is one. Ignore black, white and greys. The builder darkens a colour that is too light for white text.
4. **Font**: not needed. Decks always use Montserrat (headlines) and Roboto (body) unless the user asks for the client's fonts.
5. Record where each came from in `brand.source`, and say it in the chat so the user can correct it.

## Step 4: Gather the data

**Reporting window.** Call `get_website_overview` with no window. It returns the last 28 complete days against the 28 before. Use those `period` dates for every call below (as `start`/`end`), print them on the cover, and use the same dates for GA4. List tools return pages of rows: follow `next_cursor` up to about 400 rows.

| Slide | Calls | How to choose |
|---|---|---|
| How many people found you | `get_website_overview`; `get_analytics_summary` (`source_medium: "organic"`, `source_medium_match: "contains"`); the Google Business Profile export if given | Tile 1: visits from Google (clicks now, with before). Tile 2: times shown in Google (impressions), rounded and in words. Tile 3: leads total if you have any, else the busiest page or search. Tile 4: calls or direction requests from the Google listing if the export was given, else searches for the business by name (the brand query from `list_queries`). Each tile: `big`, `label` in plain words, `sub` with before and now |
| Searches that found you | `list_queries` (top rows by clicks); then `list_queries` with `search` for each local term: `near me`, `nearby`, `open now`, `open today`, each town, area and postcode from Step 2, and service + place (`plumber <town>`) | **Local searches first.** A local search contains "near me", "nearby", "open now/today", a place the business serves, or a service word plus a place. Put up to 5 local searches with visits at the top, then the top non-local searches by visits, 8 rows max. Columns: what people typed, visits, times you showed up, where you appear (average position as "Page 1" for 1 to 10, "Page 2" for 11 to 20; "1st result", "2nd result" for positions under 3.5). If no local search brought visits, say so in a final row ("Any 'near me' or town search: 0 visits") and in the headline, and give the closest local search in the caption. Never invent local demand |
| Leads | `get_analytics_summary` and `get_analytics_breakdown` `dimension: "landing_page"`, both with `source_medium: "organic"`, `source_medium_match: "contains"`; the Google Business Profile export | Leads from GA4 key events: group them by event name into calls (`phone`, `call`, `tel`), forms (`form`, `lead`, `contact`, `submit`), bookings (`book`, `appointment`, `reserve`) and other. GA4 counts key events, not people: say "times someone tapped call" or "forms sent". Keep Google listing numbers (calls, direction requests, website clicks) separate and labelled "from your Google listing". **If there is no lead data** (GA4 not linked and no export): use `cards` with what you can see (homepage visits, searches for the business name), what you can't see, and the fix with a date. Never estimate leads from visits |
| Top pages people visited | `list_pages` | The top 5 pages by visits now, with before and now. Name each page as the owner would ("Emergency plumbing page", "Contact page"), never the URL alone. `detail`: one plain fact (refreshed on a date, leads from that page from `get_analytics_breakdown`, or "shown 4,077 times, up from 2,693") |
| What we did | The list from Step 2b; `list_pages` for each page's result | Each item: date, plain title, page, and what it did since in plain words ("43 visits, up from 22"). `source_note` says where the list came from. If nothing could be found, say so on the slide and add `[ADD: work completed]` |
| What's next | `list_queries` (searches on page 2 with real demand), `list_pages` `trend: "declining"`, `list_target_keywords` and `get_target_page_alignment` (searches the client wants and the page that should win them), the leads gap if any | Up to 3 actions, each a plain line with its reason (a number the owner understands) and a date. A missing lead source (GA4 not linked) is action 1. A page that lost visits goes here as a plain "win back" action; this report has no separate setback slide, but a drop the owner would notice is never left out |

Use `get_page_query_mapping` (page URL + `search`) when you need to know which page a local search lands on, so the "What's next" action names the right page.

## Rules that keep the report trusted

**Plain titles for business founders.** Write for a founder who runs a business, not an SEO. Eyebrows (the small label above the headline), card titles, table columns and scorecard areas are short, standard report labels of one to four words: "Site health", "Google traffic", "Rankings", "New links", "Google access". Never phrase them as questions or slogans ("Can Google reach your pages", "Climbing Google"). Headlines are one or two plain sentences with the number in them: "The site scores 77 out of 100. Fixing one blocked folder would raise it to about 88." Avoid colon reveals ("The risk: …"), "not X but Y" contrasts, cute phrasing and dramatic words. Use common words over SEO jargon in titles ("links that help rankings" before "dofollow"); keep the technical detail in the findings, table cells, captions and speaker notes (robots.txt, LCP, canonicals, anchor text). Test: a founder who reads only the titles knows what happened and what it means for the business.

- **Only numbers the tools or the user's files returned.** Round for an owner (815,432 can be "815,432" on a tile, "about 815,000" in a sentence; never 0.04%).
- **Zero jargon on slides.** Use the word list above. If a sentence needs an SEO term, rewrite the sentence.
- **Say exactly what a number is.** A visit is a click from Google search. GA4 key events are actions, not people. Google listing numbers are from the Google listing, not the website.
- **Local honesty.** If the business gets few or no local searches, say so; do not pad the slide with non-local searches dressed up as local ones. A business that sells online should hear "nobody found you with a 'near me' search, which fits an online business".
- **No GA4, no leads.** If GA4 isn't linked and there is no Google listing export, the leads slide says so and gives the fix with a date. Never estimate calls or forms.
- **"After", never "because of".** Pair work with results only on the same page.
- **A drop the owner would notice is never hidden.** Put it on "What's next" as a plain win-back action with its numbers.
- **Mark gaps**: `[ADD: enquiries from your inbox this month]`.
- Short sentences. No em dashes.

## Step 5: Build the deck and the two downloads

1. **Write `report.json`** in the shape in `references/deck-data.md`, using the slide types in the table above. `examples/example-com-small-business.json` is a complete sample for a made-up running-shoe store (Example Running Co., example.com): copy its **structure**, never its numbers or brand. Tile numbers are formatted strings ("323", "+6%"); chart values are plain numbers. Mark each change `good: true`, `false` or `null` from the owner's view. Put the technical detail (raw positions, impressions, the full work list) in each slide's `note`, not on the slide.
2. **Build the PowerPoint** from this skill's folder:
   ```bash
   pip install python-pptx pillow 2>/dev/null || pip install --break-system-packages python-pptx pillow
   python scripts/build_deck.py report.json "Monthly website report - <site> - <Mon YYYY>.pptx"
   ```
   Read every `WARNING` line it prints and fix the cause, then run it again. If it fails, fix `report.json` and rerun. Do not fall back to markdown.
3. **Make the PDF** into the folder the user downloads from (in Claude.ai that is `/mnt/user-data/outputs`; in Claude Code, the current folder unless the user named one):
   ```bash
   python scripts/export.py "Monthly website report - <site> - <Mon YYYY>.pptx" <download folder>
   ```
   It prints one `OUTPUT pptx|pdf <path>` line per file.
   - **Check every PDF page** (render pages to images with `pdftoppm -r 60 -png <pdf> page` if you can't view a PDF). Look for text that overflows its box, headlines longer than two lines, labels that overlap, pills that run off the slide, large empty areas and charts that didn't draw. Fix `report.json` (shorter text, fewer rows, wider table columns) and rebuild both files until every page reads cleanly.
   - If a `WARNING` says no PDF could be made, say so plainly and tell the user: open the .pptx and use File → Export → PDF. Never claim a PDF you didn't make.
4. **Give the user both files**, then in the chat write:
   - the two downloads, one line each (PPTX: to edit; PDF: to send)
   - one line per slide: its headline
   - where the logo and colours came from
   - the **full published list** if it had more than the 4 items on the slide
   - **Checks before you send**: 2 or 3 numbers to spot-check in CrawlRaven, every `[ADD]` gap, whether leads came from GA4, the Google listing export or neither, the local terms you searched for, any truncated list, and "Reply with changes to the published list and I'll rebuild" when the list came from the sitemap and the user didn't review it
5. **After any change the user asks for**, rebuild the .pptx and rerun `export.py` so both files match.

`references/output-format.md` has the same report as plain text, for users who ask for text instead of a deck.
