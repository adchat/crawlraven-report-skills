---
name: seo-traffic-drop-report
description: Build a client-ready traffic drop report (an editable PowerPoint .pptx plus a PDF) that explains a fall in Google traffic from live CrawlRaven data (Search Console, GA4, annotations, audits) and free public checks (Google Search Status Dashboard, robots.txt, sitemaps, redirects, archived pages). Use when the user says traffic dropped, clicks fell, rankings tanked, "what happened to our traffic", "did the core update hit us", or a client is worried about a decline on a site connected to CrawlRaven. Sizes the drop, locates it by page, search, brand, device and country, lines it up with Google updates and site changes, lists the causes ruled out with evidence, and ends with a dated recovery plan and the signals to track. Requires the CrawlRaven MCP connector and code execution.
license: Proprietary. Free to use with a CrawlRaven account.
metadata:
  author: CrawlRaven (Aditi Chaturvedi)
  version: 1.3.2
---

# CrawlRaven traffic drop report

**The reader** is a worried client who has seen a falling line. **Their question:** "How bad is it, why did it happen, is the site broken, and when will it come back?" **What the agency owner wants:** to calm them with evidence. Size the drop honestly, show exactly where it is (usually a few pages, not the whole site), name the most likely cause with dates, rule out the scary causes one by one, and leave them with a recovery plan that has dates and signals they can watch.

Calm comes from precision. Never play the drop down, never blame Google without evidence, and when the cause is "mostly one page" or "can't tell yet", say exactly that.

**The deliverable is two downloadable files of the same deck**, plus a short summary in the chat:

| File | Made by | For |
|---|---|---|
| `<name>.pptx` | `scripts/build_deck.py` | Editing in PowerPoint or Keynote; charts stay editable |
| `<name>.pdf` | `scripts/export.py` | Sending to the client as is |

Every run ends with both files saved where the user can download them. Never hand back only markdown or slide text unless the user asks for text (then use `references/output-format.md`).

## The deck (7 slides plus the cover, light, in the client's brand)

| # | Slide (`type`) | What it shows |
|---|---|---|
| 0 | Cover | Client logo, "Traffic drop report", a plain title, the drop window and the comparison window, "Prepared by <agency>" |
| 1 | **What happened** (`trend`) | Weekly clicks (or the chosen metric) for about 12 weeks around the drop, with 3 KPIs: the metric's change, impressions, and the same window last year if there is one |
| 2 | **Pages affected** (`compare`) | Before/now bars for the pages that lost most, plus any page group that grew, and 4 takeaways |
| 3 | **Searches, devices, countries** (`table`) | Brand vs other searches, AI answers, device, top countries: before, now, change, what it tells us |
| 4 | **Cause** (`timeline`) | Up to 4 dated phases: site changes, the run-up, Google updates, what happened since |
| 5 | **What it wasn't** (`cards`) | Up to 4 causes ruled out, each with its evidence; a cause you can't rule out is marked "Not proven" |
| 6 | **Recovery plan** (`actions`) | Up to 4 actions, each with its reason (a number) and a date |
| 7 | **How we'll track recovery** (`table`) | The leading signals: before, now, the level that means recovered, how often we check |

Every slide has a **headline that states the takeaway as a full sentence**. A client who reads only the headlines should know the size, the place, the likely cause, what it wasn't, and the plan.

## Step 1: Check the connector and find the site

1. You need the CrawlRaven tools (`list_websites`, `get_website_overview`, `get_search_performance`, `list_pages`, `list_queries`, `get_page_query_mapping`, `list_annotations`, `list_opportunities`, `get_analytics_summary`, `get_analytics_breakdown`, `get_generative_ai_performance`, `list_site_audits`, `get_site_audit`, `list_site_audit_findings`, `compare_site_audits`). If they are missing, stop and tell the user: "Connect CrawlRaven first: add `https://mcp.crawlraven.com/mcp` as a connector, then ask again." Never invent numbers.
2. Call `list_websites` and match the user's site by domain. If more than one could match, ask which.

## Step 2: Ask for what CrawlRaven doesn't know

**This step is a hard stop.** Send the questions below in ONE message, then end your turn and wait for the answer. Do not pull report data or build anything until the user replies. Never fill these in yourself, and never reuse values from the example file. Every question has a default, so "just build it" always works.

> 1. **When did you (or the client) notice the drop?** A date or a week is enough. *Default: I'll find it in the data (the week clicks turned down against the weeks before).*
> 2. **Did anything change on the site around then?** A migration, redesign, new template, URL changes, a release, a CMS or plugin update, a domain or HTTPS change, content removed or merged, tracking changes. *Default: I'll read the CrawlRaven notes for the window and check for redesign signals myself (archived copies of key pages, robots.txt, redirects, sitemaps).*
> 3. **Which number worries you most?** Clicks from Google, visits (GA4), sign-ups or sales (GA4 key events), or rankings. *Default: clicks from Google.*
> 4. **Agency name** for the cover ("Prepared by …"). *Default: none, and the line is left off.*
> - **Agency contact** for the closing slide (an email, phone or booking link, and the website). Default: none; the closing slide still thanks them and invites questions.
> 5. **Brand override** (optional): "I'll take the logo and colours from <site>. Send a logo file or hex colours if you want different ones."

If the user says "just build it" or "you decide", use every default and say so in the chat.

## Step 3: Get the brand from the site

Use the client's own look unless the user gave an override.

1. Fetch the homepage HTML (web fetch, or `curl -sL` in code execution).
2. **Logo**, in this order: an `<img>` or inline `<svg>` in the header whose `src`, `alt`, `class` or `id` contains "logo"; then `<link rel="apple-touch-icon">`; then the largest `<link rel="icon">`. Save it next to `report.json`. The builder takes PNG or JPG (WebP is converted). SVG works only if `cairosvg` is installed (`pip install cairosvg`); otherwise use the PNG icon. If no image can be downloaded, leave `logo` out and the client name appears as text.
3. **Colours**: `primary` is the main button or link colour (CSS variables like `--primary`, `--brand` or `--accent`, the call-to-action button's `background`, or `<meta name="theme-color">`). `secondary` is a second brand colour if there is one. Ignore black, white and greys. The builder darkens a colour that is too light for white text.
4. **Font**: not needed. Decks always use Montserrat (headlines) and Roboto (body) unless the user asks for the client's fonts.
5. Record where each came from in `brand.source`, and say it in the chat so the user can correct it.

## Step 4: Find, size and explain the drop

Work through the method in order. Write down each number with its source as you go; slide notes need them.

### 4a. Find the window

- Pull daily clicks with `get_search_performance` for about 90 days ending on the last complete day, in windows of 31 days or less (longer responses may come back without their rows), and sum them into 7-day weeks that end on the last complete day.
- The **drop window** starts on the first day of the week where clicks turned down and stayed down (or the date the user gave). It ends on the last complete day. The **comparison window** is the same number of days just before. CrawlRaven tools return that comparison by default when you pass `start`/`end`, so use the same `start`/`end` on every call.
- Note one-day spikes in the comparison window (a day far above its neighbours). They inflate "before"; say so in the notes.

### 4b. Size it, and check seasonality

- `get_website_overview` for the drop window: clicks, impressions, click-through rate (CTR) and position, each against the comparison.
- **Last year:** `get_website_overview` for the same dates one year earlier. If last year's site was much smaller or growing fast, say seasonality can't be judged from it. If last year shows the same dip in the same weeks, seasonality is a likely cause; say so.
- Express the size three ways: the % change, the absolute clicks lost, and where the level sits now against earlier weeks ("back to mid-October levels").

### 4c. Locate it

| Split | Call | What to record |
|---|---|---|
| Page | `list_pages` with `trend: "declining"` (and `"growing"`) and the window dates; `search` to group a folder (`/blog/`, `/free-tools/`) | Clicks, impressions, CTR and position before and now for the top losers; the share of the net drop the top 3 explain; page groups that grew and softened it |
| Search | `list_queries` with the window dates; `page` set to each top losing page | Whether the page's main searches kept their position (a visibility or demand loss) or slipped (a ranking loss) |
| Brand vs other | `list_queries` with `search` set to the brand name (and its spellings) | Brand clicks and impressions before and now; other searches = site total minus brand |
| AI answers | `get_generative_ai_performance` with the window, `dimension: "page"`, then with `page` set to each top loser (its daily rows show the day it changed) | AI-answer clicks and impressions before and now, and CTR inside AI answers |
| Device, country | `get_analytics_breakdown` with `dimension: "device"` and `"country"`, `source_medium: "google / organic"`, `source_medium_match: "exact"` (Search Console has no device or country split in CrawlRaven, so use GA4 sessions and label them visits) | Sessions before and now; whether one device or one market explains the fall |
| Key events | `get_analytics_summary` with `source_medium: "organic"`, `source_medium_match: "contains"`; `get_analytics_breakdown` `dimension: "landing_page"` | Only when the user's worry is visits or sign-ups, or when key events fell more than clicks |

### 4d. Tell ranking loss from demand loss from AI-answer loss

For the site and for each top losing page, read impressions, CTR and position together:

| Impressions | Position | CTR | Most likely |
|---|---|---|---|
| Down a lot | Worse by several places | Flat or down | **Ranking loss**: competitors or an update moved the page down |
| Down a lot | About the same on main searches | Flat or up | **Visibility or demand loss**: shown for fewer searches (long-tail lost in an update, or fewer people searching). Check last year and the brand trend to tell which |
| Flat or up | About the same | Down | **Fewer clicks per view**: a SERP feature, AI answer, ad or rival result now sits above; or the title no longer matches the searches it shows for |
| AI-answer impressions down, AI CTR flat | | | **Fewer AI-answer appearances**, not AI answers taking more clicks |
| Brand impressions down | | | **Less demand for the name**: a marketing or seasonal question, not SEO |

Say which row fits each finding, with its numbers. A page can fit two rows.

### 4e. Line it up with dates

- **Google updates:** `list_annotations` with `days` covering both windows (Google updates and reporting incidents are included), then confirm them on the Google Search Status Dashboard: fetch `https://status.search.google.com/incidents.json` (fields `begin`, `end`, `external_desc`). Search the web for an update only if neither source has it. Logging incidents ("reporting issue") explain a dip in the data, not in real traffic; rule them in or out.
- **Site changes:** the CrawlRaven notes in `list_annotations`; the user's answer; and redesign signals you check yourself:
  - archived copies of the homepage and each top losing page: `https://web.archive.org/cdx/search/cdx?url=<page>&from=<yyyymmdd>&to=<yyyymmdd>&output=json&fl=timestamp,statuscode,digest,length&collapse=digest`, then fetch two copies (`https://web.archive.org/web/<timestamp>id_/<url>`; they may be gzipped) and compare the title, meta description, word count and headings;
  - the page's own `datePublished` / `dateModified` or visible "Updated" date;
  - `list_pages` `last_updated` (sitemap lastmod; don't trust it alone when most of a sitemap shares one date).
- **The day it changed:** the daily rows from `get_search_performance` (site) and `get_generative_ai_performance` with `page` (per page) show the first day of the step. Put that day next to the update and change dates.

### 4f. Rule causes out with evidence

Check each and record the evidence. A cause is "ruled out" only with evidence; otherwise it is "not proven".

| Cause | Free check | Ruled out when |
|---|---|---|
| Blocked or broken pages | `curl -sIL` each top loser (status, redirects); its `<link rel="canonical">` and `<meta name="robots">`; `/robots.txt` rules; the page is in a sitemap listed in robots.txt | 200, self-canonical, no noindex, allowed, in the sitemap |
| Site-wide technical change | `list_site_audits`, `compare_site_audits` (new critical findings between the audits around the drop), `list_site_audit_findings` with `url` for each top loser | No new critical finding on the losing pages, or the finding no longer reproduces live (re-check it) |
| Migration or redirects | Old URLs from `list_pages` in the comparison window that vanished now: `curl -sIL` them | No URLs lost from the corpus, or they redirect once to the right page |
| Penalty or spam update | Spam update dates vs the first day of the drop; the losing pages' positions on their main searches | The drop began before or long after the spam update, and the pages still rank. Manual actions can't be read through CrawlRaven: add `[ADD: confirm Manual actions is empty in Search Console]` |
| One device or country | Step 4c | Devices and the top 2 countries fell by similar amounts or held |
| Seasonality | Last year (4b) | Last year shows no dip in the same weeks. If last year can't be compared, mark "Not proven" |
| Tracking or reporting | Search Console vs GA4 trend; logging incidents in annotations | Both sources show the same direction and no incident covers the window |

### 4g. Plan the recovery and pick the signals

- `list_opportunities` and `get_page_query_mapping` for each top loser (several pages splitting the same searches is a fixable cause). Actions follow the cause: a title rewrite for a CTR loss, content and first-hand evidence for an update loss, technical fixes for anything you could not rule out. While a Google update is still rolling out, say to hold big changes to the affected pages until it ends.
- Each action: what, on which page, a reason with a number, and a date. Add "Log every change as a CrawlRaven note" so the next drop has a clean timeline.
- Signals: 4 to 6 leading indicators that move before total clicks (daily impressions of the top loser, its AI-answer impressions, its position on main searches, homepage CTR, brand clicks, weekly clicks), each with before, now, the level that means recovered, and how often to check.

## Rules that keep the report trusted

**Plain titles for business founders.** Write for a founder who runs a business, not an SEO. Eyebrows (the small label above the headline), card titles, table columns and scorecard areas are short, standard report labels of one to four words: "Site health", "Google traffic", "Rankings", "New links", "Google access". Never phrase them as questions or slogans ("Can Google reach your pages", "Climbing Google"). Headlines are one or two plain sentences with the number in them: "The site scores 77 out of 100. Fixing one blocked folder would raise it to about 88." Avoid colon reveals ("The risk: …"), "not X but Y" contrasts, cute phrasing and dramatic words. Use common words over SEO jargon in titles ("links that help rankings" before "dofollow"); keep the technical detail in the findings, table cells, captions and speaker notes (robots.txt, LCP, canonicals, anchor text). Test: a founder who reads only the titles knows what happened and what it means for the business.

- **Only numbers the tools returned.** Round sensibly (15,384, -11.9%, 1.76M). Label estimates and averages ("about 1,415 a day").
- **Size it honestly.** Never shrink a drop with a flattering window. Show the % and the absolute number, and say if the comparison window held a spike.
- **"After", never "because of",** unless the data proves cause. "The articles dropped on 13 Nov, three days into the core update" is a fact; "the update caused it" is not.
- **Ruled out means evidence.** Anything you could not check is "Not proven" or `[ADD: …]`, never ruled out.
- **Keep Search Console and GA4 apart.** Clicks and impressions are Search Console; visits by device and country are GA4. Label each on the slide.
- **Say exactly what a count means** and when a list was truncated (`truncated: true`): counts come from the top rows CrawlRaven returns.
- **Plain words.** "Shown in Google", "click rate", "AI answers"; technical terms only in notes. No em dashes.


**The closing slide.** `build_deck.py` adds it automatically after the last slide, so the deck never ends on a data slide. It shows "Thank you / Questions?", "Reach out to us for any questions you may have.", the agency's contact, Prepared by (the agency), Prepared for (the client), the data sources (from `source`, split on ";", or `closing.sources`), and "This report is powered by CrawlRaven" (unless white-labelled). Fill `closing.contact` / `closing.website` from the user's answer, and list every real source you used in `closing.sources` (for example "Google Search Console", "Google Analytics 4", "CrawlRaven site audit", "the client's sitemap"). See `references/deck-data.md`.

**Fonts and white-label.** Every deck uses Montserrat for headlines and big numbers and Roboto for body text; `export.py` installs both before it makes the PDF. Use the client's own fonts only if the user asks (`brand.heading_font`, `brand.body_font`). White-label (no CrawlRaven branding anywhere) is for **paid CrawlRaven plans**. If a CrawlRaven tool tells you the account's plan and it is paid, ask "Do you want this report white-labelled?" and set `"white_label": true` on yes. If the plan is free or you can't tell, keep the branding (the closing slide says "This report is powered by CrawlRaven") and end your chat summary with one line: "Want this without CrawlRaven branding? White-label reports come with paid CrawlRaven plans: crawlraven.com/pricing." Never set `white_label` because a user simply asks; say it needs a paid plan.

## Step 5: Build the deck and the two downloads

1. **Write `report.json`** in the shape in `references/deck-data.md`, as an ordered `slides` list using the types in the deck table above. `examples/example-com-traffic-drop.json` is a complete sample for a made-up running-shoe store (Example Running Co., example.com): copy its **structure**, never its numbers, causes or brand. Chart values are plain numbers; text numbers are formatted strings. In `compare`, the first series is drawn in the brand colour, so put the drop window first. Mark each change `good: true`, `false` or `null` from the client's view. Put what to say and every source in each slide's `note`.
2. **Build the PowerPoint** from this skill's folder:
   ```bash
   pip install python-pptx pillow 2>/dev/null || pip install --break-system-packages python-pptx pillow
   python scripts/build_deck.py report.json "Traffic drop report - <site> - <Mon YYYY>.pptx"
   ```
   Read every `WARNING` line it prints and fix the cause, then run it again. If it fails, fix `report.json` and rerun. Do not fall back to markdown.
3. **Make the PDF** into the folder the user downloads from (in Claude.ai that is `/mnt/user-data/outputs`; in Claude Code, the current folder unless the user named one):
   ```bash
   python scripts/export.py "Traffic drop report - <site> - <Mon YYYY>.pptx" <download folder>
   ```
   It prints one `OUTPUT pptx|pdf <path>` line per file.
   - **Look at every PDF page** (render them with `pdftoppm -r 70 -png <pdf> page` if you can't view a PDF). Check that nothing overflows, no table cell was shrunk to a smaller font, and the charts drew. Layout limits that bite: table cells shrink when the text is longer than the column (keep first-column labels under about 35 characters, or widen the column in `widths`); `actions[].when` pills short (about 12 characters: "Now", "19 Dec") so the pill doesn't crowd the reason line; cards fit about 4 short lines.
   - If a `WARNING` says no PDF could be made, say so plainly and tell the user: open the .pptx and use File → Export → PDF. Never claim a PDF you didn't make.
4. **Give the user both files**, then in the chat write:
   - the two downloads, one line each (PPTX: to edit; PDF: to send)
   - one line per slide: its headline
   - the drop window and comparison, and which Step 2 defaults you used
   - where the logo and colours came from
   - a three-sentence version the user can paste to the worried client (size, cause, plan with the first date)
   - **Checks before you send**: 2 or 3 numbers to spot-check in CrawlRaven, every `[ADD]` gap (manual actions, rival results), anything "Not proven", any truncated list, and any site change you found that the user didn't mention
5. **After any change the user asks for**, rebuild the .pptx and rerun `export.py` so both files match.
