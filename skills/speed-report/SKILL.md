---
name: speed-report
description: Page speed report in plain language that a client or a manager can act on. Puts the verdict first, then what real visitors get, what it costs the business, the three fixes that matter, who does each and how the result will be checked. Use when asked to write a page speed report, a Core Web Vitals report for a client, an executive summary of a performance audit, a before and after speed comparison, a competitor speed comparison, or to explain a PageSpeed score to someone who is not technical.
metadata:
  version: 1.0.0
---

# Speed report

The person who pays for speed work does not read waterfalls. They want to know whether the site is fast enough, what it costs them if it is not and what to do on Monday. This skill writes that page.

**Source.** Built from the reports the Rank Arrow team ([rankarrow.com](https://rankarrow.com)) sends to clients. Short, in plain language, conclusion first.

## Before you start (restate in four lines)
1. Who reads it and what they decide. Budget, priority, a developer's week.
2. The numbers you have. Real visitor data, lab runs, the audit.
3. What the site earns from. Leads, orders, ad views.
4. Whether there is a before to compare with, or competitors to compare against.

## Say it in their words
| Term | Write |
|---|---|
| LCP | How long until the main content shows |
| INP | How fast the page reacts to a tap |
| CLS | How much the page jumps while loading |
| TTFB | How long the server takes to answer |
| Field data, 75th percentile | What three out of four real visitors got in the last 28 days |
| Lab data | A test on a simulated mid range phone |
| Render blocking | Files that keep the screen white |

Use a technical term once, next to its plain meaning, and then stay with the plain meaning.

## The structure
```markdown
# Page speed report for <site>, <date>

## Verdict
<Passes or fails> Google's speed test for real visitors on phones. <One sentence on what that means here.>

## What visitors get (phones, last 28 days)
| What visitors feel | Now | Good is | Status |
|---|---|---|---|

## What it costs
<Share of visits that land on the slow templates. What the site's own numbers show for slow against fast visits.>

## The three fixes that matter
| Fix | What changes for visitors | Effort | Who | Expected result |
|---|---|---|---|---|

## What we checked and what we did not

## How we will know it worked
<The measure, the target and the date.>
```
One page. Everything else goes in an appendix.

## A filled example
> **Verdict.** The site fails Google's speed test for real visitors on phones. Product pages are the reason. The home page and the blog pass.
>
> | What visitors feel | Now | Good is | Status |
> |---|---|---|---|
> | Main content shows after | 3.9 s | 2.5 s or less | Too slow |
> | Page reacts to a tap in | 160 ms | 200 ms or less | Good |
> | Page jumps while loading | 0.04 | 0.1 or less | Good |
>
> **What it costs.** Product pages take 62 percent of phone visits. In your own analytics, visits where the product page showed within 2.5 s added to the cart more often than slower ones.
>
> **The three fixes that matter.** First, show the first product photo straight away. Today a slider script adds it late. One day of theme work, and the largest gain. Second, load the chat widget when a visitor scrolls. Half a day. Third, resize the product photos for phones. One day.
>
> **How we will know.** Main content within 2.5 s for three out of four phone visitors on product pages, read from Google's public data four weeks after release.

The numbers in this example are made up to show the form.

## The business case
- Use the site's own numbers first. Compare conversion or bounce for fast and slow visits from its own monitoring and analytics.
- Weight every finding by traffic. A slow template with two percent of visits is not the headline.
- When you quote an outside study, give the source and the year, and say it is someone else's site.
- Never promise a ranking or a revenue number. Say what is likely to move and how you will measure it.

## Before and after
Same pages, same tool, same device profile, the middle of three lab runs, and real visitor data for both periods. Say that real visitor data is a 28 day window, so the after number is only complete four weeks after release.

## Competitors
Public real visitor data exists for any site with enough traffic. A table of the client and three competitors on the three metrics, on phones, is fair and factual. Give the date and the source.

## Rules that matter
- Verdict first. A reader who stops after two lines still knows the answer.
- Real visitor numbers lead. Lab scores go in the appendix.
- Three fixes, not thirty. The full list is for the developer.
- Say what was not checked.
- A recommendation stays a recommendation until the client says yes.

## Output format
1. The one page report in the structure above.
2. An appendix with the full numbers, the sources and the dates.
3. The full fix list for whoever does the work.
4. Open questions, each with a recommended answer.

## Related skills
`page-speed-audit` and `core-web-vitals-report` for the numbers. `speed-regression-check` when the report explains a drop. `performance-budget` for the promise that it stays fast.

## Limits
Say where each number comes from and its date. A report built on lab data alone must say so in the verdict.
