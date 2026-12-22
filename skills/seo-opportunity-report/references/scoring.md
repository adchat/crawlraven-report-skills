# Health scores (0 to 100)

Every health score in these reports is a number out of 100, worked out the same way each time so that a score in month 3 can be fairly compared with month 1. Never use letter grades.

## Bands

| Score | Band | Colour |
|---|---|---|
| 80 to 100 | Good | green |
| 50 to 79 | Needs work | amber |
| 0 to 49 | Poor | red |

The deck picks the colour from the score. Leave `status` out unless you need to override the colour.

## How each area is scored

Start each area at 100 and take points off for every problem you can show with data. Stop at 0. Write down each deduction in the speaker notes so the client can see how the number was reached.

| Area (title shown on the slide) | What it measures | Deductions |
|---|---|---|
| **Google access** (crawlability) | robots.txt, server errors, redirects, broken internal links | robots.txt blocks a folder Google needs (CSS/JS, `/_next/`, key pages): -40. Each 1% of crawled URLs returning 5xx: -5 (max -30). Redirect chains on more than 5% of URLs: -10. More than 20 broken internal links: -10 |
| **Pages Google can index** (indexation) | important pages in Google's index | With Search Console: the share of sitemap pages that are indexed, as a percentage, is the score. Without it (a prospect): the share of a random sitemap sample that can be indexed (loads with 200, no noindex, canonical to itself), and say in the finding that it is a sample |
| **Mobile speed** (mobile speed) | Core Web Vitals, mobile | Mobile LCP above 2.5 s: -20, above 4 s: -40. CLS above 0.1: -15. INP above 200 ms: -15. Field data failing overall: -10 |
| **Page titles and content** (on-page) | titles, descriptions, H1s, duplicates | Each 1% of pages with a missing or duplicate title: -2 (max -30). Same for meta descriptions: -1 (max -15). Missing H1: -1 per 1% (max -15). Titles over 60 characters: -1 per 2% of pages (max -30). Two or more pages competing for the same search (cannibalisation) on a top-20 query: -10 each (max -30) |
| **Structured data** (structured data) | schema markup | No Organization schema: -30. Key page types (product, article, FAQ) without matching schema: -10 each (max -40). Schema errors: -10 |
| **AI search** (AI-search readiness) | llms.txt, AI crawlers allowed, citations | AI crawlers (GPTBot, ClaudeBot, PerplexityBot) blocked: -40. AI crawlers allowed but robots.txt blocks the page files (CSS/JS): -20. No llms.txt: -10. No citations in AI answers for brand or category prompts where data exists: -20 |
| **Sign-up tracking** (tracking) | analytics and conversion tracking | No conversion event set up: score 0. Event exists but fires on the wrong action or double-counts: -50 |

Area titles on the slide are the short labels above, never questions; the technical name goes in the finding or notes. Use only the areas you have data for (four to six is right). Do not guess a score for an area with no data. Leave it out and say so in the notes.

## Overall score

The weighted average of the areas you scored, rounded to a whole number:

| Area | Weight |
|---|---|
| Google access | 3 |
| Pages Google can index | 3 |
| Mobile speed | 2 |
| Page titles and content | 2 |
| Sign-up tracking | 2 |
| Structured data | 1 |
| AI search | 1 |

Reaching and listing pages count most, because nothing else matters if Google can't see the site. If an area is left out, drop its weight too.

Put the method in one line in the slide's `note`, for example: "Scored 0 to 100 from the CrawlRaven site audit on 14 Dec. Overall is weighted: reaching and listing pages count three times, schema and AI once."

## Showing change over time

In review reports (90-day, 6-month, QBR), show the move as **"62 → 78"** in the finding or a tile, using the same method both times. If the earlier score was a letter from an older report, don't convert it; just give the new number.
