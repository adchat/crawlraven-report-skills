---
name: seo-opportunity-report
description: Build a client-ready SEO opportunity report (the free audit an agency sends a prospect) for a prospect's website, as an editable PowerPoint (.pptx) and a PDF. Use when an agency or consultant asks for an SEO opportunity report, pre-sale audit, prospect audit, sales audit, pitch deck, "free audit" for a lead, or "show this prospect what they're missing" before a contract is signed. Works from public data (crawl, robots.txt, sitemaps, page HTML and schema, PageSpeed Insights, web search for competitors) and adds Search Console data when the prospect's site is in CrawlRaven. Delivers a 10-slide deck in the prospect's brand: the verdict, technical health, top issues, who is beating them, content gaps, the opportunity (labelled estimates), quick wins, a 90-day plan and the next step. Requires the CrawlRaven MCP connector and code execution.
license: Proprietary. Free to use with a CrawlRaven account.
metadata:
  author: CrawlRaven (Aditi Chaturvedi)
  version: 1.3.2
---

# CrawlRaven SEO opportunity report

Agencies send this to a prospect before a contract (it is the classic "free SEO audit"). The client-facing name is **SEO Opportunity Report**: it promises upside, not a sales pitch or a list of faults. Never call it a "pre-sale audit" on a slide.

You build the audit an agency sends a prospect before they sign. The reader is the **founder or marketing lead of the prospect**. Their question is: **"Is something really wrong with our SEO, how much is it costing us, and can these people fix it?"**

The agency owner's objective is to **win the deal**: show the gaps, the size of the opportunity and who is beating them, and create urgency **without trashing the prospect's team**. Every slide headline is a full-sentence takeaway that serves that objective. A prospect who reads only the headlines should understand the problem, the prize and the first step.

Tone rules for this report:
- Credit what works before naming what doesn't (the scorecard shows the high scores too).
- Name problems as fixable facts ("one line in robots.txt blocks…"), never as blame ("your developer broke…").
- Urgency comes from evidence (competitors' page counts, views going unclicked), never from scare words.

**The deliverable is two downloadable files of the same deck**, plus a short summary in the chat:

| File | Made by | For |
|---|---|---|
| `<name>.pptx` | `scripts/build_deck.py` | Editing in PowerPoint or Keynote; charts stay editable |
| `<name>.pdf` | `scripts/export.py` | Sending to the prospect as is |

Every run ends with both files saved where the user can download them. Never hand back only markdown or slide text unless the user asks for text.

## The deck (10 slides, light, in the prospect's brand)

| # | Slide | Type | What it shows |
|---|---|---|---|
| 0 | Cover | cover | Prospect logo, "Where <site> can grow", date prepared, "Prepared by <agency>" |
| 1 | **Summary** | `statement` | One line, then 3 tiles: the biggest gap, the biggest opportunity, the competitor ahead |
| 2 | **Site health** | `scorecard` | Overall score out of 100, then 6 scored areas: Google access (crawlability), pages Google can index (indexation), mobile speed, page titles (on-page), structured data, AI search |
| 3 | **Top issues** | `table` | Up to 6 issues: severity, pages affected, fix effort. Most damaging first |
| 4 | **Competitors** | `table` | The prospect (highlighted row) and up to 5 competitors: which searches they show up for, their pages against the prospect's |
| 5 | **Content gaps** | `compare` | Bars: pages per topic, the prospect against 2 competitors, plus 3 takeaways |
| 6 | **The opportunity** | `statement` | Searches and estimated clicks within reach, every estimate labelled |
| 7 | **Quick wins in 30 days** | `cards` | 4 fixes, each with a week, a big number and what it does |
| 8 | **90-day plan** | `timeline` | 3 phases: days 1 to 30, 31 to 60, 61 to 90 |
| 9 | **Next step** | `cta` | The ask (a call and read-only access), 3 steps, the agency's contact |

## Step 1: Check the connector and the site

1. You need the CrawlRaven tools (`list_websites`, `get_website_overview`, `list_queries`, `list_pages`, `list_opportunities`, `list_site_audits`, `get_site_audit`, `list_site_audit_findings`, `get_generative_ai_performance`). If they are missing, tell the user: "Connect CrawlRaven first: add `https://mcp.crawlraven.com/mcp` as a connector. I can still build a public-data-only audit now if you want." Build only what the user agrees to.
2. Call `list_websites` and look for the prospect's domain. **Usually it isn't there** (they are a prospect). If it is, you can use Search Console data for the opportunity slide; say so in Step 2.
3. Fetch the prospect's homepage once (`curl -sL`) to confirm it loads and to note its main services for the questions below.

## Step 2: Ask for what you can't know

**This step is a hard stop.** Send the questions below in ONE message, then end your turn and wait. Do not crawl, search or build until the user replies. Every question has a default, so "just build it" always works; use the defaults and say which ones you used.

> 1. **Competitors**: which 3 to 5 sites do you want compared? *Default: the sites that show up most in the top 3 results for <site>'s main searches, found by web search.*
> 2. **Main searches**: which 4 searches matter most to <prospect>? *Default: 4 searches I take from their homepage title, main heading and menu (for example: "<service> software", "<service> alternative", "<service> template").*
> 3. **Market**: which country? *Default: <country from the domain or the site's language; US for .com>.*
> 4. **Search Console**: <"<site> is in your CrawlRaven account, so I'll use its Search Console data for the opportunity slide." | "<site> isn't in CrawlRaven. Can the prospect give read-only access?"> *Default: public data only; the opportunity slide then says what Search Console would add.*
> 5. **Paid SEO data**: do you have Ahrefs, Semrush or DataForSEO for this prospect (an export or a connector)? *Default: no; I use free public checks and label every estimate.*
> 6. **Agency name and contact** for the cover and the last slide (an email or booking link). *Default: left off; the last slide shows [ADD: your email or booking link].*
> 7. **Brand**: I'll take the logo and colours from <site>. Send a logo or hex colours to override. *Default: from the site.*

If the user answers some and not others, use the defaults for the rest and say so in the chat. Never reuse values from the example file.

## Step 3: Get the brand from the site

Use the prospect's own look unless the user gave an override.

1. Fetch the homepage HTML (web fetch, or `curl -sL` in code execution).
2. **Logo**, in this order: an `<img>` or inline `<svg>` in the header whose `src`, `alt`, `class` or `id` contains "logo"; then `<link rel="apple-touch-icon">`; then the largest `<link rel="icon">`. On Next.js sites the header `<img>` often points at `/_next/image?url=%2Flogo.png…`: decode the `url` parameter and download `/logo.png` directly. Save it next to `report.json`. The builder takes PNG or JPG (WebP is converted). SVG works only if `cairosvg` is installed; otherwise use the PNG icon. If no image can be downloaded, leave `logo` out and the name appears as text.
3. **Colours**: `primary` is the main button or link colour (CSS variables like `--primary`, `--brand` or `--accent`, the call-to-action button's `background`, or `<meta name="theme-color">`; counting hex values in the HTML also works: the most used non-grey colour is usually the brand). `secondary` is a second brand colour if there is one. Ignore black, white and greys. The builder darkens a colour that is too light for white text.
4. **Font**: not needed. Decks always use Montserrat (headlines) and Roboto (body) unless the user asks for the client's fonts.
5. Record where each came from in `brand.source`, and say it in the chat.

## Step 4: Gather the data

Date every check (the date you ran it) and keep the raw output so you can quote it in the notes. Work in code execution; save files under one folder.

### Public checks (always)

| Check | How | Feeds |
|---|---|---|
| robots.txt | `curl -sL https://<site>/robots.txt`. Read every `Disallow` and work out what it blocks with the longest-match rule (a `Disallow: /_next/` next to `Allow: /` still blocks `/_next/…`). On Next.js, Nuxt or similar sites, a blocked build folder (`/_next/`, `/_nuxt/`, `/static/`) means Google can't fetch the CSS, JavaScript and optimised images; that is a High issue. Check whether AI crawlers (GPTBot, ClaudeBot, PerplexityBot, Google-Extended) are blocked | Scorecard (crawlability, AI readiness), issues |
| Sitemaps | Every `Sitemap:` line in robots.txt plus `/sitemap.xml`; follow sitemap index files to every child. Count URLs, group by first folder, and count how many share one `lastmod` day (a build-date stamp) | Scorecard (indexation), issues, competitor table |
| Redirects and errors | `curl -sI` on `http://`, `https://www.` and a made-up URL: expect one 301/308 to the main host and a real 404 | Scorecard (indexation) |
| Page sample | Take a random sample of up to 120 sitemap URLs (fixed seed, so it can be repeated). For each: status code, `<title>` length, meta description length, number of `<h1>`, canonical (present, self-referencing), `<meta name="robots">` (read the tag itself; the word "noindex" in body text is not a noindex), JSON-LD `@type`s, `datePublished` on articles. Report counts as "<n> of <sample> sampled" | Scorecard (on-page, schema), issues |
| Broken links | From the sample pages, collect internal links and `curl -s -o /dev/null -w "%{http_code}"` each unique one; recheck any 4xx before you report it | Issues |
| Speed | PageSpeed Insights API, mobile: `https://www.googleapis.com/pagespeedonline/v5/runPagespeed?url=<url>&strategy=mobile&category=performance&category=seo&category=accessibility&category=best-practices` for the homepage and one typical content page. Read `lighthouseResult.categories.*.score`, the `largest-contentful-paint`, `total-blocking-time`, `cumulative-layout-shift` audits, and `loadingExperience` (real-user Chrome data) if present. **If the API answers "Quota exceeded"** (the keyless quota is shared and often used up), ask the user for a free API key and add `&key=<key>`, or run the same engine locally: `npx lighthouse <url> --form-factor=mobile --output=json --chrome-flags="--headless=new --no-sandbox"` (needs Node and Chrome). Say which one you used | Scorecard (mobile speed), issues |
| AI readiness | `curl -s -o /dev/null -w "%{http_code}" https://<site>/llms.txt`; AI crawlers in robots.txt; FAQ/HowTo/Article schema from the sample | Scorecard |
| Competitors | Web search each main search from Step 2 (in the user's market). Record which domains appear in the top results and whether the prospect appears at all. Web search results can differ from a live Google page; say "web search results, <date>" on the slide. If the user named competitors, use theirs | Verdict, competitor table |
| Competitor coverage | For the prospect and each competitor, read their sitemaps (same method, cap at about 80 sitemap files; drop other-language folders like `/de/`, `/fr/`) and count URLs per topic: URLs whose address contains the topic's words (for example `report|dashboard`, `template`, `integration|connector`). Pick 3 or 4 topics that match the prospect's main searches. Skip sites whose sitemaps are too large to read in a few minutes and write "Not counted" | Competitor table, content gaps |

### CrawlRaven (only when the site is in the user's account)

| Slide | Calls | How to choose |
|---|---|---|
| Opportunity | `get_website_overview` (no window: last 28 complete days against the 28 before) | Clicks today for the "today" tile |
| Opportunity | `list_queries` (same window, `limit` 100, follow `next_cursor` up to about 400 rows) | **Striking distance**: searches at average position 4 to 20 with at least 150 views. Sum their views and current clicks. Estimated extra clicks = views × 10% (a rough click rate for a top-3 result) − current clicks, rounded. Write "estimate" on the slide and the formula in the note |
| Opportunity, verdict | `list_opportunities` (`limit` 25) | `query_conflict` rows are searches whose views split across several of the site's pages; sum their impressions for a tile ("views spread over up to <n> pages, <clicks> clicks") |
| Issues, scorecard | `list_site_audits`, then `list_site_audit_findings` with `severity: "critical"` and `limit` 10 (large responses may come back without readable rows; keep `limit` small and page with `next_cursor`) | Broken links and error pages. Recheck each one live before you report it |
| Scorecard (AI) | `get_generative_ai_performance` (`days` 28) | Clicks and views from Google's AI features, if any |

Without Search Console, the opportunity slide uses only what you can show: the searches you checked, where the prospect appears in web search, and the competitor page counts. Put "[ADD: connect Search Console to size this]" in the tile that needs it, or use the user's paid keyword data if they gave it (volume × an estimated click rate, labelled estimate).

### Picking what goes on each slide

- **Verdict**: the biggest gap is the issue with the highest severity and the widest reach (usually crawl access or speed). The biggest opportunity is the largest number of views or searches going unclicked. The competitor ahead is the one with the most pages on the prospect's core topic.
- **Scorecard**: score each area 0 to 100 with the fixed method in `references/scoring.md` (bands: 80 to 100 Good, 50 to 79 Needs work, 0 to 49 Poor; the deck colours them). Never letter grades. Area names are the short labels from that file. The `overall` `big` is the weighted score as a number; the `sub` line says in one sentence what lifts it most. List every deduction in the slide's `note`. Every finding has a number.
- **Issues**: most damaging first. Severity High (blocks crawling or indexing, or slows every page), Medium (cuts clicks: titles, broken internal links), Low (hygiene). Fix effort in plain time ("5 minutes", "2 days", "1 to 2 weeks").
- **Content gaps**: `compare` with the prospect first (brand colour). Takeaways use short `change` labels ("None", "7.6x"): the pill is about 1.1 inches wide and longer labels overlap the text beside it.
- **Quick wins**: 4 cards, each doable in 30 days, each tied to an issue or opportunity slide.
- **90-day plan**: 3 phases, 4 or 5 short items each (keep each phase under about 150 characters so the text stays at its largest size).

## Rules that keep the audit trusted

**Plain titles for business founders.** Write for a founder who runs a business, not an SEO. Eyebrows (the small label above the headline), card titles, table columns and scorecard areas are short, standard report labels of one to four words: "Site health", "Google traffic", "Rankings", "New links", "Google access". Never phrase them as questions or slogans ("Can Google reach your pages", "Climbing Google"). Headlines are one or two plain sentences with the number in them: "The site scores 77 out of 100. Fixing one blocked folder would raise it to about 88." Avoid colon reveals ("The risk: …"), "not X but Y" contrasts, cute phrasing and dramatic words. Use common words over SEO jargon in titles ("links that help rankings" before "dofollow"); keep the technical detail in the findings, table cells, captions and speaker notes (robots.txt, LCP, canonicals, anchor text). Test: a founder who reads only the titles knows what happened and what it means for the business.

- **Only numbers you measured or the tools returned**, each with its date. Round sensibly.
- **Label every estimate** "estimate" on the slide and give the formula in the note. Never present an estimate as a forecast or a promise.
- **Say what a sample is**: "103 of 120 sampled", never "103 pages".
- **Web search is not a rank tracker.** Say "shows up for" and "web search results, <date>", not "ranks #1".
- **Page counts are not rankings.** Say so in the content-gaps caption.
- **Recheck before you accuse**: every broken link, noindex or 404 is confirmed live on the day.
- **No trashing.** No "terrible", "disaster", "neglected". Pair each problem with its fix.
- **Mark gaps** `[ADD: …]` (contact details, search volume without a keyword tool).
- Plain words the prospect would use on client-facing slides: "views" for impressions, "the main content shows at 4.4s" for LCP. No em dashes.


**The closing slide.** `build_deck.py` adds it automatically after the last slide, so the deck never ends on a data slide. It shows "Thank you / Questions?", "Reach out to us for any questions you may have.", the agency's contact, Prepared by (the agency), Prepared for (the client), the data sources (from `source`, split on ";", or `closing.sources`), and "This report is powered by CrawlRaven" (unless white-labelled). Fill `closing.contact` / `closing.website` from the user's answer, and list every real source you used in `closing.sources` (for example "Google Search Console", "Google Analytics 4", "CrawlRaven site audit", "the client's sitemap"). See `references/deck-data.md`.

**Fonts and white-label.** Every deck uses Montserrat for headlines and big numbers and Roboto for body text; `export.py` installs both before it makes the PDF. Use the client's own fonts only if the user asks (`brand.heading_font`, `brand.body_font`). White-label (no CrawlRaven branding anywhere) is for **paid CrawlRaven plans**. If a CrawlRaven tool tells you the account's plan and it is paid, ask "Do you want this report white-labelled?" and set `"white_label": true` on yes. If the plan is free or you can't tell, keep the branding (the closing slide says "This report is powered by CrawlRaven") and end your chat summary with one line: "Want this without CrawlRaven branding? White-label reports come with paid CrawlRaven plans: crawlraven.com/pricing." Never set `white_label` because a user simply asks; say it needs a paid plan.

## Step 5: Build the deck and the two downloads

1. **Write `report.json`** in the shape in `references/deck-data.md`: a top-level block (`client`, `site`, `report_title: "SEO opportunity report"`, `cover_title: "Where <site> can grow"`, `cover_subtitle: "Prepared <date> …"`, `agency`, `source`, `footer`, `brand`) and an ordered `slides` list using the types in the deck table above. `examples/example-com-opportunity.json` is a complete sample for a made-up running-shoe store (Example Running Co., example.com): copy its **structure**, never its numbers or brand. Tile numbers are formatted strings ("11,384"); chart values are plain numbers. Put what to say, the sources and the formulas in each slide's `note`.
2. **Build the PowerPoint** from this skill's folder:
   ```bash
   pip install python-pptx pillow 2>/dev/null || pip install --break-system-packages python-pptx pillow
   python scripts/build_deck.py report.json "SEO opportunity report - <site> - <Mon YYYY>.pptx"
   ```
   Read every `WARNING` line and fix the cause, then run it again. If it fails, fix `report.json` and rerun. Do not fall back to markdown.
3. **Make the PDF** into the folder the user downloads from (in Claude.ai that is `/mnt/user-data/outputs`; in Claude Code, the current folder unless the user named one):
   ```bash
   python scripts/export.py "SEO opportunity report - <site> - <Mon YYYY>.pptx" <download folder>
   ```
   It prints one `OUTPUT pptx|pdf <path>` line per file.
   - **Look at every PDF page** (render pages to images with `pdftoppm -r 80 -png` if you can't view a PDF). Check that no text overflows its box or overlaps another (cards with 3-line titles, long pills, a last `cta` step touching the contact line), that the charts drew, and that no slide is mostly empty. If a page is broken, shorten the text in `report.json` and rebuild both files.
   - If a `WARNING` says no PDF could be made, say so and tell the user to open the .pptx and use File → Export → PDF. Never claim a PDF you didn't make.
4. **Give the user both files**, then in the chat write:
   - the two downloads, one line each (PPTX: to edit; PDF: to send)
   - one line per slide: its headline
   - where the logo and colours came from
   - the defaults you used from Step 2
   - **Checks before you send**: the 2 or 3 claims the prospect is most likely to check (the robots.txt line, the speed test, a competitor's page count) with how to repeat each; every estimate and its formula; every `[ADD]`; anything you couldn't check (index coverage without Search Console, rankings without a rank tracker); and a reminder to read the issues slide with the prospect's team in mind
5. **After any change the user asks for**, rebuild the .pptx and rerun `export.py` so both files match.

`references/output-format.md` has the same audit as plain text, for users who ask for text instead of a deck.
