---
name: seo-6-month-review
description: Build a client-ready 6-month SEO review deck for renewal time from live CrawlRaven data (Search Console, GA4, site audits, opportunities, work notes), measured against the baseline of the 28 days before the engagement started. Use when the user asks for a 6-month review, a renewal deck, a half-year SEO report, an ROI story, or "show the client what six months got them" for a site connected to CrawlRaven. Delivers two downloads (an editable PowerPoint .pptx and a PDF) of a 9 to 10 slide renewal story in the client's brand: the numbers, before and after, the growth trend, goal progress, the biggest wins, everything delivered, the one point to improve with its fix and a date (between two sets of wins), more wins, and a proposal for the next 6 months. Always asks first which source proves the work done, and asks for the engagement start date. Requires the CrawlRaven MCP connector and code execution.
license: Proprietary. Free to use with a CrawlRaven account.
metadata:
  author: CrawlRaven (Aditi Chaturvedi)
  version: 1.3.2
---

# CrawlRaven 6-month SEO review

**The reader** is a client at month 6, deciding whether to renew. **Their question:** "What did six months of SEO get us, against where we started, and is it worth another six?" **The agency owner's objective:** win the renewal with an ROI story from the start to now: wins first, the one point that needs improvement with its fix (sandwiched between wins), more wins, then a clear proposal for the next 6 months.

**Before you build anything, ask where the proof of work comes from and when the engagement started (Step 2).** Never skip that question, even when the request already gives the goal and agency.

**The deliverable is two downloadable files of the same deck**, plus a short client summary in the chat:

| File | Made by | For |
|---|---|---|
| `<name>.pptx` | `scripts/build_deck.py` | Editing in PowerPoint or Keynote; charts stay editable |
| `<name>.pdf` | `scripts/export.py` | Sending to the client as is |

Every run ends with both files saved where the user can download them. Never hand back only markdown or slide text unless the user asks for text.

## The windows

- **Start date**: the day the engagement started (asked in Step 2).
- **Baseline**: the 28 days before the start date. Every "before" number comes from here.
- **Blocks**: 28-day blocks counted forward from the start date (start to start + 27, and so on), up to 6 blocks (168 days, about six months). Use only complete blocks: the review ends on the last day of the last block that ends on or before `latest_complete_date`. If that gives fewer than 6 blocks, the review is shorter than six months: print the real dates on the cover and say "20 weeks" (or whatever it is) in the notes and the chat. Never stretch the numbers to six months.
- **Now**: the last block. Every "now" number comes from here, so before and now always compare 28 days with 28 days.

## The deck (light, in the client's brand)

| # | Slide (type) | What it shows |
|---|---|---|
| 0 | Cover | Client logo, "Your 6-month review", the review dates and the baseline dates, "Prepared by <agency>" |
| 1 | **6 months in numbers** (`tiles`) | Up to 4 big numbers: growth against the baseline, clicks above the starting pace, the work total, the biggest new source of clicks |
| 2 | **Before and after** (`table`) | The baseline next to now, measure by measure, with the change coloured. Includes any fall the client would notice, pointing to the improvement slide |
| 3 | **Google traffic** (`trend`) | Clicks per 28-day block from the baseline to now, with 3 KPIs |
| 4 | **Goal progress** (`goal`) | Only when the user gave a goal. The blocks against a straight line to the goal |
| 5 | **Biggest wins** (`bars`) | Baseline and now clicks for the 5 pages that gained most, a screenshot of the top page, and why each grew |
| 6 | **Work delivered** (`work`) | The proof of work: totals over the whole review, then the 4 items with the best results |
| 7 | **What needs improvement** (`setback`) | The one point below the baseline, its evidence, and the fix with a date |
| 8 | **More wins** (`table` of searches, or `positions`) | Searches that reached or climbed page one since the start, including searches the site wasn't shown for before |
| 9 | **The next 6 months** (`timeline`) | The proposal: 3 phases with dated actions, tied to the goal. This is the renewal ask |

The order is the sandwich: wins (slides 1 to 6), the one point to improve (7), more wins (8), then the proposal (9). Every slide has a **headline that states the takeaway as a full sentence**. A client who reads only the headlines should get the whole story: what they got, the proof, the one thing being fixed, and why to renew.

## Step 1: Check the connector and find the site

1. You need the CrawlRaven tools (`list_websites`, `get_website_overview`, `get_search_performance`, `list_queries`, `list_pages`, `get_page_query_mapping`, `list_site_audits`, `get_site_audit`, `list_site_audit_findings`, `compare_site_audits`, `list_opportunities`, `get_prioritized_seo_plan`, `list_annotations`, `list_target_keywords`, `get_analytics_summary`, `get_analytics_breakdown`). If they are missing, stop and tell the user: "Connect CrawlRaven first: add `https://mcp.crawlraven.com/mcp` as a connector, then ask again." Never invent numbers.
2. Call `list_websites` and match the user's site by domain. If more than one could match, ask which.
3. Call `get_website_overview` with no window to learn `latest_complete_date`.

## Step 2: Ask for what CrawlRaven doesn't know

**This step is a hard stop.** Send the questions below in ONE message, then end your turn and wait for the answer. Do not pull data, fetch the sitemap or build anything until the user replies. Never fill these in yourself, and never reuse values from the example file. Every question has a default, so "just build it" always works.

### The proof of work (ALWAYS ask, every run, first)

The everything-delivered slide is the agency's proof of work, so you always ask where it should come from. This question is asked **even if the user already gave the goal, start date and agency**, and even if a repo or sitemap is obvious to you. The only exception: the user's request already names the source in words ("use the sitemap", "take it from this repo", "here's my log"). "Just build it" with no source named does **not** count; ask anyway.

Ask it as a numbered choice, with these options in this order:

> **Which source should I use as proof of the work done since the engagement started?**
> 1. **This repo**: only when you are running inside a git repository (for example in Claude Code). Name it: "This repo (`<repo name>`): I'll read the commits to the content folder."
> 2. **Another GitHub repo**: tell me the repo, the folder the content lives in, and how a file maps to a live URL (for example `content/blog/<slug>.mdx` is `/blog/<slug>`).
> 3. **The sitemap** (suggested default): I'll pick what went live since the start date from <site>'s sitemap and show you the list to confirm.
> 4. **Another source**: a log you keep (Google Sheet, Excel or CSV file, Notion or Airtable page, dashboard). Send the link or the file.
> 5. **Several of these**: name them and I'll merge them without duplicates.

Leave option 1 out when you are not inside a git repository. Mark the sitemap as the suggested default if the user has no preference.

### The other inputs (ask only for what's missing, in the same message)

- **Engagement start date** (required for this report): "When did the work start? If you don't say, I'll use <today − 6 months> and label it as assumed on the cover and in the notes."
- **Agency name** for the cover ("Prepared by …"). Default: none, and the line is left off.
- **Agency contact** for the closing slide (an email, phone or booking link, and the website). Default: none; the closing slide still thanks them and invites questions.
- **Goal**: a number and a date (example: 20,000 clicks a month by June 2027). Default: no goal, and the goal slide is skipped; say so in the chat.
- **The renewal offer** (optional): "Anything the next-6-months slide must include (scope, new services, budget)? Default: I'll propose the next steps from the data and leave `[ADD]` for scope and price."
- **Brand override** (optional): "I'll take the logo and colours from <site>. Send a logo file or hex colours if you want different ones."

Put the proof-of-work question **first** in the message, then the others. If the user answers the other questions but not the proof-of-work one, ask it again on its own. If they reply "you choose", "whatever is easiest" or "just build it", use the defaults (the sitemap, start = today − 6 months marked as assumed, no goal, no agency line) and say so.


**The closing slide.** `build_deck.py` adds it automatically after the last slide, so the deck never ends on a data slide. It shows "Thank you / Questions?", "Reach out to us for any questions you may have.", the agency's contact, Prepared by (the agency), Prepared for (the client), the data sources (from `source`, split on ";", or `closing.sources`), and "This report is powered by CrawlRaven" (unless white-labelled). Fill `closing.contact` / `closing.website` from the user's answer, and list every real source you used in `closing.sources` (for example "Google Search Console", "Google Analytics 4", "CrawlRaven site audit", "the client's sitemap"). See `references/deck-data.md`.

**Fonts and white-label.** Every deck uses Montserrat for headlines and big numbers and Roboto for body text; `export.py` installs both before it makes the PDF. Use the client's own fonts only if the user asks (`brand.heading_font`, `brand.body_font`). White-label (no CrawlRaven branding anywhere) is for **paid CrawlRaven plans**. If a CrawlRaven tool tells you the account's plan and it is paid, ask "Do you want this report white-labelled?" and set `"white_label": true` on yes. If the plan is free or you can't tell, keep the branding (the closing slide says "This report is powered by CrawlRaven") and end your chat summary with one line: "Want this without CrawlRaven branding? White-label reports come with paid CrawlRaven plans: crawlraven.com/pricing." Never set `white_label` because a user simply asks; say it needs a paid plan.

## Step 2b: Build the list of published work

Use the source the user chose. Whatever the source, also read `list_annotations` (`days` = the days from the start date to today, manual notes dated in the window) and merge those notes in, without duplicates. Keep only work dated inside the review. Each item needs a date, a title, a page URL, and whether it is **New** or **Updated**.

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
3. Candidates are sitemap URLs that either (a) have a usable `lastmod` inside the window, or (b) appear in `list_pages` for the now window with impressions and **no impressions in the baseline** (new to Google since the start). For a file whose `lastmod` you ignored, every URL in it is a candidate.
4. For each candidate (about 40 per month of the window, most impressions first; fetching pages is cheap, so take them all when you can), fetch the page and read its own dates: JSON-LD `datePublished` / `dateModified`, `article:published_time` / `article:modified_time`, or a visible "Published" / "Updated" date. A `datePublished` in the window is **New**; an older `datePublished` with a `dateModified` in the window is **Updated**. A page with no date of its own that is new to Google in the window is listed as **New** with the label "first seen in Google <date>" and no publish date.
5. Drop anything you can't date by one of these rules. Never use `lastmod` as the published date on the slide.
6. **Programmatic sections.** When one folder has dozens of candidates (generated channel, location or template pages), don't list them one by one and don't trust their page dates, which often reset when the data refreshes. Report the folder as one grouped item, counting only its pages with no impressions in the baseline ("48 new channel pages started showing in Google"), and ask the user in the review step whether they count as work done in the review.
7. **Batches.** If many pages share one `dateModified` day (say 30 on one date), keep them but say "a batch of 31 pages refreshed on 13 Sep" in the list, so the user can confirm it was real work.

**Show the list before you build** when it came from the sitemap, this repo or another GitHub repo: a numbered list of date, title, URL, New/Updated, and how each was found (for long lists, group by month and date: "Sep: 66 new; 7 Sep: 24 guides, /resources/..."). Ask: "Is this what you shipped since <start>? Add, remove or rename anything, or say go." When the user gave a log, build straight away and show the list in the chat afterwards.

**Pick what goes on the slide.** The slide fits 4 items. The first stat is the total ("265 pages published or updated: 167 new, 98 refreshed"). Choose the 4 with the best results in the now window (clicks, impressions, position from `list_pages`), and put the rest in the slide's `note` (new pages by month) and in the chat, so nothing the agency did is lost.

## Step 3: Get the brand from the site

Use the client's own look unless the user gave an override.

1. Fetch the homepage HTML (web fetch, or `curl -sL` in code execution).
2. **Logo**, in this order: an `<img>` or inline `<svg>` in the header whose `src`, `alt`, `class` or `id` contains "logo"; then `<link rel="apple-touch-icon">`; then the largest `<link rel="icon">`. Save it next to `report.json`. The builder takes PNG or JPG (WebP is converted). SVG works only if `cairosvg` is installed (`pip install cairosvg`); otherwise use the PNG icon. If no image can be downloaded, leave `logo` out and the client name appears as text.
3. **Colours**: `primary` is the main button or link colour (CSS variables like `--primary`, `--brand` or `--accent`, the call-to-action button's `background`, or `<meta name="theme-color">`). If the HTML has none, count the hex colours in the main stylesheet and take the most-used non-grey one. `secondary` is a second brand colour if there is one. Ignore black, white and greys. The builder darkens a colour that is too light for white text.
4. **Font**: not needed. Decks always use Montserrat (headlines) and Roboto (body) unless the user asks for the client's fonts.
5. Record where each came from in `brand.source`, and say it in the chat so the user can correct it.

## Step 4: Gather the data

Use the windows above for every call (`start`/`end` as `YYYY-MM-DD`). `list_pages`, `list_queries` and `get_analytics_summary` compare a window with the period just before it, not with the baseline, so **call each tool once for the baseline and once for now, and join the rows yourself by page URL or search**. List tools return pages of rows: follow `next_cursor` up to about 400 rows; if a response is too large, lower `limit` and page through, or use `search` to fetch the specific pages and searches you need.

| Slide | Calls | How to choose |
|---|---|---|
| In numbers | Everything below | The 4 strongest **true** numbers, in this order: clicks per 28 days baseline to now (as a %), clicks above the starting pace (sum of the blocks minus the baseline × the number of blocks; say how in the note), the work total, the biggest new source of clicks (a section or page group with no impressions in the baseline), searches that reached page one, organic key events if they rose. Each tile has a `big` number, a `label`, and a `sub` line with the before and now |
| Before and after | `get_website_overview` with `start`/`end` = the first block (its `previous` is the baseline) and = the last block; `list_pages` for the sections that matter; `get_analytics_summary` (`source_medium: "organic"`, `source_medium_match: "contains"`) for baseline and now | 5 to 7 rows: clicks, times shown, share who clicked, average position, the biggest new section, then any measure the client watches that fell (homepage, key events), coloured red. Columns: measure, before, now, change |
| Growth trend | `get_website_overview` with `start`/`end` for each block (each call's `previous` gives the block before, so the first call also returns the baseline) | Points: the baseline, then each block, labelled by end date; the first is "<date> (before)". KPIs: clicks in the last block and the change on the baseline, the best block, total clicks since the start. The `callout` names any Google update from `list_annotations` that explains a dip |
| Goal | The same blocks | The first point is the baseline. `on_track` is the straight line from the baseline to the goal on the goal date. Percent of the way = (now − baseline) ÷ (goal − baseline). Mark a goal the user didn't give with `example: true`, or skip the slide |
| Biggest wins | `list_pages` for baseline and for now; `get_analytics_breakdown` `dimension: "landing_page"` (organic) for key events on those pages | The 5 pages with the biggest click gain, baseline to now. `change` is "New" when the page had no impressions in the baseline, else the %. `detail` gives the cause the data shows (position, impressions) or GA4 key events. Screenshot of the top page if you can take one |
| Everything delivered | The list from Step 2b; `list_pages` (now window) for each item's result | Each item: date, title, page, and what it did in the now window. `source_note` says where the list came from. If nothing could be found, say so and add `[ADD: work completed]` |
| Needs improvement | `get_analytics_summary` and `get_analytics_breakdown` (`landing_page`, organic) for baseline and now; `list_pages` for the pages involved; `list_annotations` | The single point that matters most to the business and is below the baseline: organic key events or revenue if they fell, else the page or section that lost the most clicks. Explain it with evidence. The fix names what changes, on which page, and **a date**. `measure` says how you'll know it worked. Name any other large fall in the note and in the plan |
| More wins | `list_queries` for baseline and now (top rows, or `search` per search); `get_page_query_mapping`; `list_target_keywords` | 4 to 6 searches that reached or climbed page one: position before (or "Not shown" when the site had no impressions for it in the baseline), position now, clicks now. Check "Not shown" with a `search` call on the baseline window before you print it. Prefer the client's target keywords |
| Next 6 months | `get_prioritized_seo_plan`, `list_opportunities`, the fix, the gap to the goal | 3 phases of about 2 months, each with 3 or 4 dated actions with a number behind them. Phase 1 starts with the fix. Show what reaching the goal needs (the gap ÷ months left). Scope or price the user didn't give is `[ADD: …]` |

GA4: if `linked` is false, skip key events, say "GA4 isn't linked" in the notes, and pick the point to improve from Search Console alone. **Check GA4 tracking across the baseline**: if organic sessions jump suddenly (a tag added, consent changed), don't compare sessions across that date; say so in the note and use key events or Search Console instead.

## Rules that keep the report trusted

**Plain titles for business founders.** Write for a founder who runs a business, not an SEO. Eyebrows (the small label above the headline), card titles, table columns and scorecard areas are short, standard report labels of one to four words: "Site health", "Google traffic", "Rankings", "New links", "Google access". Never phrase them as questions or slogans ("Can Google reach your pages", "Climbing Google"). Headlines are one or two plain sentences with the number in them: "The site scores 77 out of 100. Fixing one blocked folder would raise it to about 88." Avoid colon reveals ("The risk: …"), "not X but Y" contrasts, cute phrasing and dramatic words. Use common words over SEO jargon in titles ("links that help rankings" before "dofollow"); keep the technical detail in the findings, table cells, captions and speaker notes (robots.txt, LCP, canonicals, anchor text). Test: a founder who reads only the titles knows what happened and what it means for the business.

- **Only numbers the tools returned.** Round sensibly (14,207 not 14207.0; 0.88% not 0.008773). Label anything computed ("above the starting pace") with how it was computed in the note.
- **Before always means the baseline**, the 28 days before the start, and now always means the last 28-day block. Never compare a 28-day number with a six-month total.
- **Wins, the one point to improve, more wins.** The detail of the bad news appears once, on the improvement slide, with its fix and a date. The before-and-after table still shows any fall the client would notice, in red. Never leave out a fall.
- **Say exactly what a count means.** "No impressions before the start", not "for the first time" or "never". If a list was truncated (`truncated: true`), say in the notes that counts come from the top rows CrawlRaven returns.
- **"After", never "because of".** Pair work with results only on the same page.
- **Explain a drop with evidence**, or say the cause isn't clear yet.
- **Keep Search Console and GA4 apart.** GA4 can say a page brought a key event; it can't say which search brought the visitor.
- **No invented work.** Every published item traces to the user's log, a commit, a CrawlRaven note, or a date on the page itself.
- **A review shorter than six months says so**, and an assumed start date is labelled on the cover subtitle and in the chat.
- **Mark gaps** CrawlRaven can't see: `[ADD: …]`.
- Plain words the client would use. No jargon on slides (say "times Google showed the site", "share of people who clicked"). No em dashes.

## Step 5: Build the deck and the two downloads

1. **Write `report.json`** in the shape in `references/deck-data.md` (top-level cover fields, then an ordered `slides` list, each with a `type`). `examples/example-com-6-month.json` is a complete sample for a made-up running-shoe store (Example Running Co., example.com): copy its **structure**, never its numbers, goal or brand. Tile numbers are formatted strings ("14,207", "+39%"); chart values are plain numbers. Mark each change `good: true`, `false` or `null` from the client's view (a lower position is good). Put what to say in each slide's `note`.
2. **Build the PowerPoint** from this skill's folder:
   ```bash
   pip install python-pptx pillow 2>/dev/null || pip install --break-system-packages python-pptx pillow
   python scripts/build_deck.py report.json "6-month SEO review - <site> - <Mon YYYY>.pptx"
   ```
   Read every `WARNING` line it prints and fix the cause (a missing logo, a fix with no date, a slide with no headline, too many rows), then run it again. If it fails, fix `report.json` and rerun. Do not fall back to markdown.
3. **Make the PDF** into the folder the user downloads from (in Claude.ai that is `/mnt/user-data/outputs`; in Claude Code, the current folder unless the user named one):
   ```bash
   python scripts/export.py "6-month SEO review - <site> - <Mon YYYY>.pptx" <download folder>
   ```
   It prints one `OUTPUT pptx|pdf <path>` line per file. It renders the PDF with LibreOffice, installing it and the Montserrat and Roboto fonts when it can.
   - **Open the PDF and look at every page** (render pages to images with `pdftoppm -r 72 -png` if you can't view a PDF). Check that nothing overflows its box, titles in the work list fit on one line, table text is one size, the same screenshot isn't used twice, and the charts drew. If a page is broken, fix `report.json` (shorter text) and rebuild both files.
   - If a `WARNING` says no PDF could be made, say so plainly in the chat and tell the user: open the .pptx and use File → Export → PDF. Never claim a PDF you didn't make.
4. **Give the user both files**, then in the chat write:
   - the two downloads, one line each (PPTX: to edit; PDF: to send)
   - one line per slide: its headline, so they can scan the story
   - the windows (start, baseline, blocks, now), "assumed" if the start date was, and the real length if under six months
   - where the logo and colours came from
   - a **client summary** (under 100 words: the result against the baseline, the work, the one thing being fixed, the proposal, a link to the deck)
   - the **full published list** if it had more than the 4 items on the slide
   - **Checks before you send**: 2 or 3 numbers to spot-check in CrawlRaven, every `[ADD]` gap, any truncated list, any GA4 tracking change, anything the user didn't give (goal, agency, start date, renewal scope), and "Reply with changes to the published list and I'll rebuild" when the list came from the sitemap and the user didn't review it
5. **After any change the user asks for**, rebuild the .pptx and rerun `export.py` so both files match.

`references/output-format.md` has the same report as plain text, for users who ask for text instead of a deck.
