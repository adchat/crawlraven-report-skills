---
name: seo-link-building-report
description: Build a client-ready monthly link building report (an editable PowerPoint .pptx plus a PDF) that proves link value - links earned, each one verified live on its page, their quality, and what moved on the target pages - from the user's outreach or link log (sheet, Excel, CSV, Notion, Airtable, dashboard) or a backlink tool export, plus live Search Console data from CrawlRaven. Use when the user asks for a link building report, backlink report, outreach report, digital PR or link swap report, or "what links did the client get this month". Never claims a link that isn't verified live, and never shows an authority score the user didn't supply. Requires the CrawlRaven MCP connector and code execution.
license: Proprietary. Free to use with a CrawlRaven account.
metadata:
  author: CrawlRaven (Aditi Chaturvedi)
  version: 1.3.2
---

# CrawlRaven link building report

**The reader** is a client paying for links: a founder or marketing lead who has been promised "high quality backlinks" and has been burned before by lists of links that vanished or were worthless.

**Their question** is: **"Which links did I actually get this month, are they any good, and are they doing anything for the pages I care about?"**

**The agency owner's objective** is to prove link value: every link is real (live on the page today), its quality is shown honestly, and the target pages' movement in Google is shown next to it. A client who can click every link and see it on the page renews; a client who finds one dead link stops trusting the whole report.

**Before you build anything, ask the user for the link log (Step 2).** Never skip that question.

**The deliverable is two downloadable files of the same deck**, plus a short chat summary:

| File | Made by | For |
|---|---|---|
| `<name>.pptx` | `scripts/build_deck.py` | Editing in PowerPoint or Keynote; charts stay editable |
| `<name>.pdf` | `scripts/export.py` | Sending to the client as is |

Every run ends with both files saved where the user can download them. Never hand back only markdown or slide text unless the user asks for text.

## The deck (cover + 6 slides)

| # | Slide | Type | What it shows |
|---|---|---|---|
| 0 | Cover | cover | Logo, month, client name, period dates, "Prepared by <agency>" |
| 1 | **New links** | `tiles` | 4 tiles: links verified live (and on how many sites), followed share, relevant share, average authority (or "Not provided") |
| 2 | **Best links** | `table` | Up to 8 links: linking page, live date, authority, anchor text, target page, link type |
| 3 | **Link quality** | `compare` | Links by authority band when the user gave authority; otherwise by link type (followed, nofollow, sponsored, ugc), saying why |
| 4 | **Pages that got links** | `table` (or `bars`) | For each page the links point to: links received, times shown in Google, clicks and average position, before and now; plus the searches that page wants |
| 5 | **Linking sites** | `trend` | Sites linking to the client over time, only if the user gave a source with history (backlink tool export, DataForSEO snapshots). Skip the slide otherwise and say so |
| 6 | **What's next** | `actions` | Up to 4 actions: links to fix, target pages to aim at, deals to close, data to add, each with a date |

Every slide has a **headline that states the takeaway as a full sentence**. A client who reads only the headlines should know how many real links they got and what moved.

## Step 1: Check the connector and find the site

1. You need the CrawlRaven tools (`list_websites`, `get_website_overview`, `get_search_performance`, `list_queries`, `list_pages`, `get_page_query_mapping`, `list_target_keywords`, `get_target_page_alignment`, `list_annotations`, `get_analytics_summary`, `get_analytics_breakdown`). If they are missing, stop and tell the user: "Connect CrawlRaven first: add `https://mcp.crawlraven.com/mcp` as a connector, then ask again." Never invent numbers.
2. Call `list_websites` and match the client's site by domain. If more than one could match, ask which.

## Step 2: Ask for what CrawlRaven doesn't know

**This step is a hard stop.** Send the questions below in ONE message, then end your turn and wait for the answer. Do not fetch any page or build anything until the user replies. Never fill these in yourself, and never reuse values from the example file. Every question has a default.

### 1. The proof of work: the links built (ALWAYS ask, every run, and ask it first)

The links are the agency's proof of work, so you always ask where the list comes from, even if the user already gave the other answers. The only exception: the request already names the source in words ("here's my outreach sheet", "use this Ahrefs export").

> **Where should I take this month's links from?**
> 1. **Your outreach or link log** (suggested): a Google Sheet, Excel or CSV file, Notion or Airtable page, or dashboard where you record each link (linking page URL, date live, target page; anchor and authority if you track them). Send the link or the file.
> 2. **A backlink tool export**: Ahrefs, Semrush or DataForSEO "new backlinks" for the client's domain in this period, if you have one. I'll still check each link live.
> 3. **Neither**: paste the list of live link URLs (the pages that link to the client), one per line, with the date each went live if you know it.
> 4. **Several of these**: name them and I'll merge them without duplicates.

If they reply "you choose", ask for option 3: without a log or an export there is no other honest source of links.

### 2. The other questions (same message, each with its default)

- **Authority scores**: "Do you have an authority score for each linking site (Ahrefs DR, Semrush AS, Moz DA, DataForSEO rank) in your log or export?" **Default: none.** Authority then shows as "Not provided" and the quality mix shows link types instead of authority bands. Never look up or estimate an authority score yourself.
- **Target pages**: "Which pages were the links meant to help, and which searches should those pages win?" **Default: the pages the verified links point to**, and the searches CrawlRaven shows for those pages (plus `list_target_keywords` if the user saved any).
- **Referring domains history** (optional): "Do you have a referring-domains history (a backlink tool's overview export or monthly snapshots)?" **Default: none; the trend slide is skipped.**
- **Agency name** for the cover. **Default: none**, the line is left off.
- **Agency contact** for the closing slide (an email, phone or booking link, and the website). Default: none; the closing slide still thanks them and invites questions.
- **Brand override**: "I'll take the logo and colours from <site>. Send a logo file or hex colours if you want different ones." **Default: from the site.**

Put the links question **first**. If the user answers the others but not that one, ask it again on its own.


**The closing slide.** `build_deck.py` adds it automatically after the last slide, so the deck never ends on a data slide. It shows "Thank you / Questions?", "Reach out to us for any questions you may have.", the agency's contact, Prepared by (the agency), Prepared for (the client), the data sources (from `source`, split on ";", or `closing.sources`), and "This report is powered by CrawlRaven" (unless white-labelled). Fill `closing.contact` / `closing.website` from the user's answer, and list every real source you used in `closing.sources` (for example "Google Search Console", "Google Analytics 4", "CrawlRaven site audit", "the client's sitemap"). See `references/deck-data.md`.

**Fonts and white-label.** Every deck uses Montserrat for headlines and big numbers and Roboto for body text; `export.py` installs both before it makes the PDF. Use the client's own fonts only if the user asks (`brand.heading_font`, `brand.body_font`). White-label (no CrawlRaven branding anywhere) is for **paid CrawlRaven plans**. If a CrawlRaven tool tells you the account's plan and it is paid, ask "Do you want this report white-labelled?" and set `"white_label": true` on yes. If the plan is free or you can't tell, keep the branding (the closing slide says "This report is powered by CrawlRaven") and end your chat summary with one line: "Want this without CrawlRaven branding? White-label reports come with paid CrawlRaven plans: crawlraven.com/pricing." Never set `white_label` because a user simply asks; say it needs a paid plan.

## Step 2b: Build and verify the link list

**Read the source.**
- A Google Sheet link: read it through a connector if one is connected, else fetch `https://docs.google.com/spreadsheets/d/<id>/export?format=csv&gid=<gid>` (works only if the sheet is shared "anyone with the link"). An uploaded `.xlsx` or `.csv`: read it in code execution (`pandas.read_excel` or `read_csv`). Notion, Airtable or a dashboard: use its connector or an export; if you can't open it (sign-in wall), say so plainly and ask for an export or a pasted list. Never pretend you read it.
- Find the columns by their headers: linking page URL, date live, target page, anchor, authority, status. If they aren't clear, show the first 3 rows and ask which column is which. Never guess a date.
- A backlink tool export: keep rows with a first-seen date in the window. Treat it as a list of candidates, not proof.
- Keep links whose live date (or first-seen date) is inside the reporting window. A link with no date is listed with "date not recorded" only if the user confirms it was built this month.
- Drop any column with partner names, email addresses or other personal data before you go on. They never go on a slide or in the notes.

**Verify every link live.** For each linking page, in code execution:
1. Fetch the page with a normal browser user agent (`curl -sL -A "Mozilla/5.0 ..."`, timeout about 20 seconds). Record the HTTP status.
2. Find every `<a href>` whose host is the client's domain (any subdomain or path). No such tag means the link is **not live**, whatever the log says.
3. For each tag, record the `href` (the target page), the **anchor text** (the tag's text; for an image link, `[image] <alt>`), and the **link type** from `rel`: `nofollow`, `sponsored` or `ugc` if present, otherwise **followed**. `noopener` and `noreferrer` don't change the type.
4. If the page fails to load (403, 5xx, timeout), try once more later in the run. Still failing: mark it "could not check on <date>" and leave it out of the totals; list it in the chat. A link the user says is live but you couldn't see is never counted as verified.
5. Note mismatches with the log (the log says dofollow, the page says nofollow; a different target page). These go on the quality slide and in "What's next".

One linking page can carry several links to the client: count **links** as linking pages verified, and **sites** as distinct linking domains, and say which you mean.

**Relevance.** A link is relevant when the linking page's topic matches the client's audience. Judge it from the linking page's title and headings, not the domain name. Say how you judged it in the notes ("13 of 14 are on pages about YouTube or creators").

**Show the list before you build** when it came from a pasted list or a backlink export: a numbered list of linking page, date, target, anchor, type and live status. Ask: "Is this the work you want to report? Add or remove anything, or say go." When the user gave their own log, build straight away and show the verified list in the chat afterwards.

## Step 3: Get the brand from the site

Use the client's own look unless the user gave an override.

1. Fetch the homepage HTML (web fetch, or `curl -sL` in code execution).
2. **Logo**, in this order: an `<img>` or inline `<svg>` in the header whose `src`, `alt`, `class` or `id` contains "logo"; then `<link rel="apple-touch-icon">`; then the largest `<link rel="icon">`. Save it next to `report.json`. The builder takes PNG or JPG (WebP is converted). SVG works only if `cairosvg` is installed (`pip install cairosvg`); otherwise use the PNG icon. If no image can be downloaded, leave `logo` out and the client name appears as text.
3. **Colours**: `primary` is the main button or link colour (CSS variables like `--primary`, `--brand` or `--accent`, the call-to-action button's `background`, or `<meta name="theme-color">`). `secondary` is a second brand colour if there is one. Ignore black, white and greys. The builder darkens a colour that is too light for white text.
4. **Font**: not needed. Decks always use Montserrat (headlines) and Roboto (body) unless the user asks for the client's fonts.
5. Record where each came from in `brand.source`, and say it in the chat so the user can correct it.

## Step 4: Gather the data

**Reporting window.** Call `get_website_overview` with no window. It returns the last 28 complete days against the 28 before. Use those `period` dates as the window for links (live date inside it) and for every call below. If the user asks for a calendar month, use it for both.

| Slide | Source and calls | How to choose |
|---|---|---|
| Links earned | The verified list | Tile 1: links verified live, with the number of sites and where they came from (guest posts, swaps, PR, directories) if the log says. Tile 2: followed share ("12 of 14"). Tile 3: relevant share. Tile 4: average authority from the user's scores, or `big: "Not provided"` with a sub line saying what to send |
| Best links | The verified list | Up to 8 rows, best first: followed, relevant, descriptive anchor, deeper target page, higher authority (only if given). Columns: linking page (domain · short page title), live date, authority (score or "Not provided"), anchor text, points to (plain page name), type (`{"text": "Followed", "status": "good"}`; nofollow or sponsored with `"status": "bad"`). The rest go in the `note` |
| Quality mix | The verified list | With authority from the user: `compare` with bands 0 to 20, 21 to 40, 41 to 60, 61+ in the tool's own scale, named in the caption. Without it: categories Followed, Nofollow, Sponsored, UGC (drop empty ones), and a takeaway saying authority wasn't provided. Mismatches with the log are takeaways |
| Target pages | `list_pages` with `search` set to each target page's path; `list_queries` with `page` set to each target page URL; `get_page_query_mapping` (page URL) to see which searches the page owns; `list_target_keywords` and `get_target_page_alignment` for the searches the client wants that page to win | One row per target page: links received this month, times shown in Google before and now, clicks before and now, average position before and now. Then up to 4 rows for the searches that page should win (target keywords first, else non-brand searches with real impressions). Split brand searches out: links don't drive brand searches, and a brand drop must not be read as a link failure. Colour each cell `good`/`bad` from the client's view (a lower position is good) |
| Referring domains | The user's history (backlink tool overview export or snapshots) | Only with a source from the user. `trend` with one point per month (and the latest snapshot, labelled by its date), KPIs: referring domains now and the change, new and lost last month, the tool's site score if it has one, named exactly ("DataForSEO domain rank", "Ahrefs DR"). Skip the slide without a source and say so in the chat |
| What's next | The verified list, the log's open deals, the target page rows, `list_pages` `trend: "declining"` | Up to 4 actions with dates: fix links that don't match the deal (nofollow, wrong target, missing), aim new links at target pages that need them (position 8 to 20 with real impressions, or a page that lost clicks), close deals agreed in the log, and add missing data (authority). Suggest descriptive anchors when most anchors are the brand name |

`list_annotations` (`days: 45`) shows Google updates and manual notes in the window; mention a core update in the target pages note when it overlaps.

## Rules that keep the report trusted

**Plain titles for business founders.** Write for a founder who runs a business, not an SEO. Eyebrows (the small label above the headline), card titles, table columns and scorecard areas are short, standard report labels of one to four words: "Site health", "Google traffic", "Rankings", "New links", "Google access". Never phrase them as questions or slogans ("Can Google reach your pages", "Climbing Google"). Headlines are one or two plain sentences with the number in them: "The site scores 77 out of 100. Fixing one blocked folder would raise it to about 88." Avoid colon reveals ("The risk: …"), "not X but Y" contrasts, cute phrasing and dramatic words. Use common words over SEO jargon in titles ("links that help rankings" before "dofollow"); keep the technical detail in the findings, table cells, captions and speaker notes (robots.txt, LCP, canonicals, anchor text). Test: a founder who reads only the titles knows what happened and what it means for the business.

- **Never claim a link you didn't see.** A link counts only when you fetched the page in this run and found the `<a href>` to the client. Report the check date on the slides.
- **Authority only from the user.** Use the scores in their log or export, named by tool. Otherwise write "Not provided" (or "authority not provided"). Never look up, estimate or average a score from anywhere else.
- **Report the link type the page shows**, not the one the log or the deal promised, and flag the difference.
- **"After", never "because of".** Movement on a target page came after the links went live; links are one cause among many. Never credit links for brand search changes.
- **Show the bad with the good.** A link that went missing, a nofollow where a followed link was promised, a target page that lost clicks: each goes on the slide where it belongs and in "What's next".
- **No personal data.** No partner names, email addresses, prices paid or deal terms on slides or notes. Domains and page titles are fine.
- **Only numbers the tools or the user's files returned.** Round sensibly. `[ADD: …]` for gaps.
- Plain words the client would use. No em dashes.

## Step 5: Build the deck and the two downloads

1. **Write `report.json`** in the shape in `references/deck-data.md`, using the slide types in the table above. `examples/example-com-link-building.json` is a complete sample for a made-up running-shoe store (Example Running Co., example.com): copy its **structure**, never its numbers, links or brand. Tile numbers are formatted strings; chart values are plain numbers. Put the full verified list (every link with its date, anchor, target and type) in the notes of the best links slide.
2. **Build the PowerPoint** from this skill's folder:
   ```bash
   pip install python-pptx pillow 2>/dev/null || pip install --break-system-packages python-pptx pillow
   python scripts/build_deck.py report.json "Link building report - <site> - <Mon YYYY>.pptx"
   ```
   Read every `WARNING` line it prints and fix the cause, then run it again. If it fails, fix `report.json` and rerun. Do not fall back to markdown.
3. **Make the PDF** into the folder the user downloads from (in Claude.ai that is `/mnt/user-data/outputs`; in Claude Code, the current folder unless the user named one):
   ```bash
   python scripts/export.py "Link building report - <site> - <Mon YYYY>.pptx" <download folder>
   ```
   It prints one `OUTPUT pptx|pdf <path>` line per file.
   - **Check every PDF page** (render pages to images with `pdftoppm -r 60 -png <pdf> page` if you can't view a PDF). Look for table cells in a smaller font than their neighbours (the text is too long for the column: shorten it or widen the column with `widths`), labels that wrap into the next row, headlines longer than two lines, pills that run off the slide and large empty areas. Fix `report.json` and rebuild both files until every page reads cleanly.
   - If a `WARNING` says no PDF could be made, say so plainly and tell the user: open the .pptx and use File → Export → PDF. Never claim a PDF you didn't make.
4. **Give the user both files**, then in the chat write:
   - the two downloads, one line each (PPTX: to edit; PDF: to send)
   - one line per slide: its headline
   - where the logo and colours came from
   - the **full verified link list**: linking page, live date, target, anchor, type, checked on <date>
   - **Checks before you send**: links that could not be checked or were missing (with the status code), every mismatch with the log, whether authority was provided and by which tool, 2 or 3 numbers to spot-check in CrawlRaven, every `[ADD]` gap, and "Reply with changes to the link list and I'll rebuild"
5. **After any change the user asks for**, rebuild the .pptx and rerun `export.py` so both files match.

`references/output-format.md` has the same report as plain text, for users who ask for text instead of a deck.
