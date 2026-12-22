# Output format: 6-month SEO review as text

Use this only when the user asks for text instead of the deck. It follows the same slides, in the same order (wins, the one point to improve, more wins, the proposal). Headlines are full sentences that state the takeaway. Keep each bullet to one line.

```
# 6-month SEO review: <client> · <D Mon> to <D Mon YYYY>
Measured against <D Mon> to <D Mon>, the 28 days before we started (<"assumed start date" if the user didn't give one>; <"covers N weeks" if under six months>). Source: Search Console and GA4 via CrawlRaven. Prepared by <agency, if given>.

## 1 · Six months in numbers: <sentence>
- <big number>: <label> (<before> to <now>)
- ... (up to 4)

## 2 · Before and after: <sentence>
| Measure | Before (<baseline dates>) | Now (<last block dates>) | Change |
- <measure>: <before> · <now> · <change>
- ... (5 to 7 rows, falls included)

## 3 · Growth trend: <sentence>
- Clicks per 28 days: <baseline> (before), <block 1>, ... <block 6>
- Best block: <clicks> (ending <date>) · Since the start: <total clicks>
- <Google update that explains a dip, if any>

## 4 · Goal progress: <sentence>   (only with a goal from the user)
- Start (baseline): <clicks> · Now: <clicks> · Goal: <clicks> by <date>
- On a straight line we'd be at <clicks> today · <x>% of the way

## 5 · Biggest wins: <sentence>
1. <page>: <before> to <now> clicks (<% or New>) · <detail>
2. ... (5 pages)

## 6 · Everything delivered: <sentence>
- <n> pages published or updated (<new> new, <updated> refreshed); new pages by month: <list>
- <date> <title> (<page>): <result in the last 28 days>
(list every item, grouped by month and date; say where the list came from. If nothing was found: "No published work could be found. [ADD: work completed]")

## 7 · What needs improvement: <sentence>
- <metric>: <baseline> to <now> (<%>)
- Why: <evidence>
- Fix: <what, on which page> · by <date> · we'll know it worked when <measure>

## 8 · More wins: <sentence>
- <search>: position <before, or Not shown> to <now> · <clicks> clicks in the last 28 days
- ... (4 to 6)

## 9 · The next 6 months: <sentence>
- <phase 1 when>: <title> · <action with date> · <action with date>
- <phase 2 when>: ...
- <phase 3 when>: ... (what reaching the goal needs; [ADD: scope and price] if not given)

## Client summary
<Under 100 words: the result against the baseline, the work, the one thing being fixed, the proposal, a link to the deck.>

## Checks before you send
- Spot-check in CrawlRaven: <2 or 3 numbers>
- Gaps: <[ADD] items, and the goal, agency, start date or renewal scope if the user didn't give them>
- Truncation and tracking: <truncated lists; any GA4 tracking change across the baseline>
```
