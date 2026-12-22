# Output format: 90-day SEO review as text

Use this only when the user asks for text instead of the deck. It follows the same slides, in the same order (the one thing behind sits between two wins). Headlines are full sentences that state the takeaway. Keep each bullet to one line.

```
# 90-day SEO review: <client> · <D Mon> to <D Mon YYYY>
Measured against <D Mon> to <D Mon>, the 28 days before we started (<"assumed start date" if the user didn't give one>). Source: Search Console and GA4 via CrawlRaven. Prepared by <agency, if given>.

## 1 · 90-day wins: <sentence>
- <big number>: <label> (<before> to <now>)
- ... (up to 4)

## 2 · Trend since the start: <sentence>
- Weekly clicks: <w1>, <w2>, ... <w13> (baseline average: <n> a week)
- Clicks, last 28 days: <baseline> to <now> (<%>) · Times shown: <baseline> to <now> (<%>) · Average position: <baseline> to <now>
- <Google update in the quarter, if any>

## 2b · Goal progress: <sentence>   (only with a goal from the user)
- Start (baseline): <clicks> · Now: <clicks> · Goal: <clicks> by <date>
- On a straight line we'd be at <clicks> today · <x>% of the way

## 3 · Technical health: <sentence>
- With a before audit: <issues before> to <issues now>, by category; biggest fixes: <list>
- Without one: <check>: <finding> (<good / check / fix>) ... and "No site check was stored before <start>, so there is no before count."
- <technical work the user gave, or [ADD: technical fixes shipped this quarter]>

## 4 · Content shipped: <sentence>
- <n> pages published or updated (<new> new, <updated> refreshed)
- <date> <title> (<page>): <result in the last 28 days>
(list every item, grouped by date for long lists; say where the list came from: the content log, GitHub commits, or the sitemap checked against each page's own dates. If nothing was found: "No published work could be found for this quarter. [ADD: work completed]")

## 5 · Still behind: <sentence>
- <metric>: <baseline> to <now> (<%>)
- Why: <evidence>
- Fix: <what, on which page> · by <date> · we'll know it worked when <measure>

## 6 · Rankings moving: <sentence>
- <big stat with what it means>
- <search>: position <baseline> to <now>
- ... (up to 4)

## 7 · The next 90 days: <sentence>
1. <action> · <reason with a number> · <date>
2. ... (up to 4; the fix is action 1)

## Client summary
<Under 100 words: the result against the baseline, the work, the one thing being fixed, a link to the deck.>

## Checks before you send
- Spot-check in CrawlRaven: <2 or 3 numbers>
- Gaps: <[ADD] items, and the goal, agency or start date if the user didn't give them>
- Truncation and tracking: <truncated lists; any GA4 tracking change across the baseline>
```
