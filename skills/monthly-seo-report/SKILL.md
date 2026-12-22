---
name: monthly-seo-report
description: Build a client-ready monthly SEO report deck (PowerPoint .pptx) from live CrawlRaven data (Search Console, GA4, work notes, SEO opportunities). Use when the user asks for a monthly SEO report, client update, monthly client deck, renewal deck, or "what did the client get this month" for a site connected to CrawlRaven. Delivers two downloads (an editable PowerPoint .pptx and a PDF) of a 9-slide renewal story in the client's brand (wins first, native editable charts, one setback paired with its fix and a date) and an invoice summary under 120 words. Always asks first which source proves the work done (this repo, another GitHub repo, the sitemap or a log). Requires the CrawlRaven MCP connector and code execution.
license: Proprietary. Free to use with a CrawlRaven account.
metadata:
  author: CrawlRaven (Aditi Chaturvedi)
  version: 2.6.2
  template: https://crawlraven.com/seo-reports/monthly-seo-report-template
---

# CrawlRaven monthly SEO report

You build the monthly report an agency sends a client it wants to keep. The reader's question is: **"What did I get for my money this month, and what happens next?"** The deck answers it as a renewal story: the wins first, the proof behind them, the one thing that went wrong with its fix and a date, then next month.

**Before you build anything, ask the user where the proof of work comes from (Step 2).** Never skip that question, even when the request already gives the goal, start date and agency.

**The deliverable is two downloadable files of the same deck**, plus a short invoice summary in the chat:

| File | Made by | For |
|---|---|---|
| `<name>.pptx` | `scripts/build_deck.py` | Editing in PowerPoint or Keynote; charts stay editable |
| `<name>.pdf` | `scripts/export.py` | Sending to the client as is |

Every run ends with both files saved where the user can download them. Never hand back only markdown or slide text unless the user asks for text.

## The deck (9 slides plus a closing slide, light, in the client's brand)

| # | Slide | What it shows |
|---|---|---|
| 0 | Cover | Client logo, month, client name, period dates, "Prepared by <agency>" |
| 1 | **This month's wins** | Up to 4 big-number tiles. The first is the strongest win |
| 2 | **Traffic from Google** | Weekly clicks, this period against the previous one, plus 3 KPIs (clicks, impressions, pages gaining clicks) |
| 3 | **Goal progress** | 28-day clicks since the start date against a straight line to the goal. Only when the user gave a goal |
| 4 | **What grew** | Before/now bars for the top 5 pages by click gain, and a screenshot of the top page if you have one |
| 5 | **Rankings** | How many searches reached Google's first page, and the position climbs of up to 4 searches |
| 6 | **Work delivered** | The work done this month, each item with what it did since |
| 7 | **One thing to fix** | The one setback, its evidence, and the fix with a date |
| 8 | **Next month** | Up to 3 actions, each with its reason and a date |
| 9 | **Closing** (added automatically) | Thank you and questions, Prepared by, data sources, Powered by CrawlRaven |

Every slide has a **headline that states the takeaway as a full sentence**. A client who reads only the headlines should get the whole story.

## Step 1: Check the connector and find the site

1. You need the CrawlRaven tools (`list_websites`, `get_website_overview`, `get_search_performance`, `list_pages`, `list_queries`, `list_annotations`, `list_opportunities`, `get_analytics_summary`, `get_analytics_breakdown`). If they are missing, stop and tell the user: "Connect CrawlRaven first: add `https://mcp.crawlraven.com/mcp` as a connector, then ask again." Never invent numbers.
2. Call `list_websites` and match the user's site by domain. If more than one could match, ask which.

## Step 2: Ask for what CrawlRaven doesn't know

**This step is a hard stop.** Send the questions below, then end your turn and wait for the answer. Do not pull data, fetch the sitemap or build anything until the user replies. Never fill these in yourself, and never reuse values from the example file.

### The proof of work (ALWAYS ask, every run)

The published-work slide is the agency's proof of work, so you always ask where it should come from. This question is asked **even if the user already gave the goal, start date and agency**, and even if a repo or sitemap is obvious to you. The only exception: the user's request already names the source in words ("use the sitemap", "take it from this repo", "here's my log"). "Just build it" with no source named does **not** count; ask anyway.

Ask it as a numbered choice, with these options in this order:

> **Which source should I use as proof of the work done this month?**
> 1. **This repo**: only when you are running inside a git repository (for example in Claude Code). Name it: "This repo (`<repo name>`): I'll read the commits to the content folder."
> 2. **Another GitHub repo**: tell me the repo, the folder the content lives in, and how a file maps to a live URL (for example `content/blog/<slug>.mdx` is `/blog/<slug>`).
> 3. **The sitemap**: I'll pick what went live this month from <site>'s sitemap and show you the list to confirm.
> 4. **Another source**: a log you keep (Google Sheet, Excel or CSV file, Notion or Airtable page, dashboard). Send the link or the file.
> 5. **Several of these**: name them and I'll merge them without duplicates.

Leave option 1 out when you are not inside a git repository. Mark the sitemap as the suggested default if the user has no preference.

### The other inputs (ask only for what's missing, in the same message)

- **Agency name** for the cover ("Prepared by …"). If they say none, leave it off.
- **Agency contact** for the closing slide (an email, phone or booking link, and the website). Default: none; the closing slide still thanks them and invites questions.
- **Goal**: a number and a date (example: 8,000 clicks a month by May 2027), and the **start date** of the engagement. With no goal, the goal slide is skipped; say so in the chat.
- **Brand override** (optional): "I'll take the logo and colours from <site>. Send a logo file or hex colours if you want different ones."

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
| Wins | Everything below | Pick the 4 strongest **true** wins, in this order of preference: a page group that grew a lot (free tools, a blog section), searches that reached page one, pages that started showing in Google, organic key events or impressions if they rose. Each tile has a `big` number, a `label`, and a `sub` line with the before and now |
| Trend | `get_search_performance` for the current window, and again for the previous window | Sum the daily clicks into four 7-day weeks per window, labelled by start date ("12 Nov"). Never show daily numbers. KPIs: clicks and impressions from the overview, and pages gaining clicks (the count of `list_pages` rows with a click gain, and the total gain) |
| Goal | `get_website_overview` with `start`/`end` for each 28-day block, counting back from the current period's end to the start date | Up to 6 blocks: if there are more, use the first block and the last 5. Label each by its end date. `on_track` is the straight line from the first block to the goal on the goal date. Percent of the way = (now − start) ÷ (goal − start) |
| What grew | `list_pages` | Sort by click gain (`change.clicks.absolute`) and take the top 5. The detail line gives the cause the data shows (position, impressions or CTR before and now) or GA4 key events on that page. Pages of one type that grew together (all `/free-tools/` pages, say) make a good win tile |
| Rankings | `list_queries` | **Reached page one** = position now 10 or better, and before worse than 10 or no previous impressions. Count them, sum their clicks, and count how many had no previous impressions. Climbs: up to 4 searches with the biggest position gains that now sit on or near page one and have real impressions |
| Published | The list from Step 2b (log, GitHub or sitemap, plus CrawlRaven notes); `list_pages` for each page's result | Each item: date (or "New"/"Updated" when only "first seen in Google" is known), title, page, and what that page did since. `source_note` says where the list came from ("From your content log", "From GitHub commits to /content/blog", "From the sitemap, checked against each page's own dates"). If nothing could be found, say so on the slide and add `[ADD: work completed]` |
| One thing to fix | `list_pages` `trend: "declining"`; `get_analytics_summary` with `source_medium: "organic"`, `source_medium_match: "contains"`; `get_analytics_breakdown` `dimension: "landing_page"` with the same filter; Google updates from `list_annotations` | Pick the single setback that matters most to the business: organic key events or revenue if they fell, else the page that lost the most clicks. Explain it with evidence (lost impressions, a position drop, a CTR drop, a Google update in the window). The fix names what changes, on which page, and **a date**. `measure` says how you'll know it worked |
| Next month | `list_opportunities`, plus the fix | Up to 3 actions, each a plain line with its reason (a number) and a date. The fix is action 1 |

GA4: if `linked` is false, skip key events, say "GA4 isn't linked" in the notes, and pick the setback from Search Console alone.

## Rules that keep the report trusted

**Plain titles for business founders.** Write for a founder who runs a business, not an SEO. Eyebrows (the small label above the headline), card titles, table columns and scorecard areas are short, standard report labels of one to four words: "Site health", "Google traffic", "Rankings", "New links", "Google access". Never phrase them as questions or slogans ("Can Google reach your pages", "Climbing Google"). Headlines are one or two plain sentences with the number in them: "The site scores 77 out of 100. Fixing one blocked folder would raise it to about 88." Avoid colon reveals ("The risk: …"), "not X but Y" contrasts, cute phrasing and dramatic words. Use common words over SEO jargon in titles ("links that help rankings" before "dofollow"); keep the technical detail in the findings, table cells, captions and speaker notes (robots.txt, LCP, canonicals, anchor text). Test: a founder who reads only the titles knows what happened and what it means for the business.

- **Only numbers the tools returned.** Round sensibly (14,207 not 14207.0; 0.88% not 0.008773).
- **Wins first, one setback.** The bad news appears once, on slide 7, with its fix and a date. Clicks that fell overall still show as a red KPI on the traffic slide. Never leave out a fall the client would notice.
- **Say exactly what a count means.** "No impressions the month before", not "for the first time" or "never". If a list was truncated (`truncated: true`), say in the speaker notes that counts come from the top rows CrawlRaven returns.
- **"After", never "because of".** Pair work with results only on the same page.
- **Explain a drop with evidence**, or say the cause isn't clear yet.
- **Keep Search Console and GA4 apart.** GA4 can say a page brought a key event; it can't say which search brought the visitor.
- **No invented work.** Every published item traces to the user's log, a commit, a CrawlRaven note, or a date on the page itself. If none of those turns anything up, say so on the slide and add `[ADD: work completed]`.
- **Mark gaps** CrawlRaven can't see: `[ADD: who outranks the client for X]`.
- Plain words the client would use. No em dashes.

## Step 5: Build the deck and the two downloads

1. **Write `report.json`** in the shape in `references/deck-data.md`. `examples/example-com-monthly.json` is a complete sample for a made-up running-shoe store (Example Running Co., example.com): copy its **structure**, never its numbers, goal or brand. Tile numbers are formatted strings ("14,207", "+179%"); chart values are plain numbers. Mark each change `good: true`, `false` or `null` from the client's view (a lower position is good). Put what to say in each slide's `note`.
2. **Build the PowerPoint** from this skill's folder:
   ```bash
   pip install python-pptx pillow 2>/dev/null || pip install --break-system-packages python-pptx pillow
   python scripts/build_deck.py report.json "Monthly SEO report - <site> - <Mon YYYY>.pptx"
   ```
   Read every `WARNING` line it prints and fix the cause (a missing logo, a fix with no date, a slide with no headline), then run it again. If it fails, fix `report.json` and rerun. Do not fall back to markdown.
3. **Make the PDF** into the folder the user downloads from (in Claude.ai that is `/mnt/user-data/outputs`; in Claude Code, the current folder unless the user named one):
   ```bash
   python scripts/export.py "Monthly SEO report - <site> - <Mon YYYY>.pptx" <download folder>
   ```
   It prints one `OUTPUT pptx|pdf <path>` line per file. It renders the PDF with LibreOffice, installing it and the Montserrat and Roboto fonts when it can.
   - **Open the PDF and look at every page** (render pages to images if you can't view a PDF). Check that nothing overflows its box and that the charts drew. If a page is broken, fix `report.json` (shorter text) and rebuild both files.
   - If a `WARNING` says no PDF could be made, say so plainly in the chat and tell the user: open the .pptx and use File → Export → PDF. Never claim a PDF you didn't make.
4. **Give the user both files**, then in the chat write:
   - the two downloads, one line each (PPTX: to edit; PDF: to send)
   - one line per slide: its headline, so they can scan the story
   - where the logo and colours came from
   - the **invoice summary** (under 120 words: the work delivered, three headline numbers, a link to the deck)
   - the **full published list** if it had more than the 4 items on the slide
   - **Checks before you send**: 2 or 3 numbers to spot-check in CrawlRaven, every `[ADD]` gap, any truncated list, anything the user didn't give (goal, agency), and "Reply with changes to the published list and I'll rebuild" when the list came from the sitemap and the user didn't review it
5. **After any change the user asks for**, rebuild the .pptx and rerun `export.py` so both files match.

`references/output-format.md` has the same report as plain text, for users who ask for text instead of a deck.
