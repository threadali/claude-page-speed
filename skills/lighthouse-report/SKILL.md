---
name: lighthouse-report
description: Lighthouse and PageSpeed Insights report reader that explains what each audit means and turns the report into a short fix plan ranked by the score points and seconds each fix wins back. Includes a script that reads the JSON report, and explains how the performance score is weighted and why it changes between runs. Use when asked to explain a Lighthouse report or one of its audits, such as what reduce unused JavaScript means, to improve a Lighthouse or PageSpeed Insights score, why the score is low or keeps changing, or how to run Lighthouse from the command line.
metadata:
  version: 1.0.0
---

# Lighthouse report

Lighthouse lists dozens of audits and gives no order. This skill reads the report, shows where the score is lost and returns the few fixes that win most of it back.

**Source.** Built from the way the Rank Arrow team ([rankarrow.com](https://rankarrow.com)) reads lab reports for clients. The score is a tool for finding causes. It is not the goal.

## Make a report
- In Chrome, open DevTools, choose Lighthouse, pick Mobile and Performance, and run it in a private window with extensions off.
- From a terminal, with Node installed.
```
npx lighthouse https://example.com/ --only-categories=performance --output=json --output-path=report.json
```
- From PageSpeed Insights, which runs Lighthouse on Google servers and adds real visitor data on top.

Run three or five times and keep the middle run. One run can be off by five points or more.

## The summary script
```
python scripts/lighthouse_summary.py report.json
python scripts/lighthouse_summary.py report.json --top 12 --json
```
It reads a Lighthouse JSON report or a saved PageSpeed Insights API answer. It reads the metric weights from the report itself, so it stays right when Lighthouse changes them. Real output for a public sample report of a slow test page, shortened to the first five fixes.

```
Lighthouse 13.9.1, mobile run
Performance score: 32

Where the points go (lab numbers from one run)
  metric value         score  weight  points lost
  LCP    10.9 s            0     25%         25.0
  TBT    1,060 ms         25     30%         22.5
  FCP    6.8 s             2     10%          9.8
  SI     8.3 s            19     10%          8.1
  CLS    0.1              90     25%          2.5

Fixes by estimated saving
  1. Minimize main-thread work (1050 ms) helps TBT  [mainthread-work-breakdown]
  2. JavaScript execution time (1050 ms) helps TBT  [bootup-time]
  3. Avoid long main-thread tasks (1050 ms) helps TBT  [long-tasks]
  4. Render-blocking requests (850 ms) helps FCP  [render-blocking-insight]
  5. Use efficient cache lifetimes (600 ms) helps LCP  [cache-insight]
```

## How the score is built
| Metric | Weight | What it measures |
|---|---|---|
| Total Blocking Time | 30 | How long the main thread was too busy to respond during load |
| Largest Contentful Paint | 25 | When the main content showed |
| Cumulative Layout Shift | 25 | How much the page jumped during load |
| First Contentful Paint | 10 | When anything showed |
| Speed Index | 10 | How quickly the visible area filled in |

The run copies a mid range phone on a slow 4G connection. That is slower than most desks, on purpose.

## Read it in this order
1. Real visitor data, when the report is from PageSpeed Insights. It decides pass or fail.
2. The metric table. Which metric loses the most points.
3. The LCP element and its breakdown.
4. Audits with an estimated saving, largest first.
5. The facts. Total weight, request count, main thread time, third party cost, element count.

## What each audit points at
| Audit says | It means | Go to |
|---|---|---|
| Document request latency, reduce initial server response time | The server answers slowly | `server-response-time` |
| Render blocking requests | CSS or scripts hold back the first paint | `render-blocking-resources` |
| LCP breakdown, LCP request discovery | The main element is found late or loads slowly | `fix-lcp` |
| Improve image delivery, properly size images, defer offscreen images | Images are too big, in old formats or loaded too soon | `image-optimization` |
| Font display | Text waits for a web font | `web-font-loading` |
| Reduce unused JavaScript, minify JavaScript, legacy JavaScript, duplicated JavaScript | Too much script is shipped | `javascript-bundle-size` |
| Minimize main thread work, JavaScript execution time, long tasks | Script keeps the page from responding | `fix-inp` |
| Third parties | Tags and widgets from other companies cost time | `third-party-scripts` |
| Layout shift culprits | Something moves after it is drawn | `fix-cls` |
| Use efficient cache lifetimes | Files are not cached long enough | `cache-headers` |
| Enable text compression | Text files travel uncompressed | `cdn-and-compression` |
| Optimize DOM size | Too many elements on the page | `fix-inp` |
| Page prevented back or forward cache restoration | Going back reloads the page | `instant-navigation` |
| Avoid non composited animations | Animation runs on the main thread | `smooth-animations` |

## Rules that matter
- A lab score is not what Google ranks on. Real visitor data is.
- Compare runs only when the tool, the device profile and the page are the same.
- Blocking time in the lab stands in for INP. It predicts it loosely.
- Estimated savings are estimates. Fix the top one and run again before trusting the rest.
- Never serve a lighter page to the test than to visitors. That is cloaking and it fixes nothing.

## Output format
1. Score and the device profile, with the number of runs.
2. The metric table sorted by points lost.
3. Five fixes at most, each with the saving, the metric it moves and the skill to use.
4. The facts worth knowing in one line each.
5. Real visitor numbers when present, or a plain note that they are missing.

## Related skills
`page-speed-audit` for the whole job. `core-web-vitals-report` for the real visitor verdict. `performance-budget` to run Lighthouse on every change.

## Limits
Say how many runs were made, on which device profile and from where. The script was run on a report from Lighthouse 13. Older reports use other audit names, and the script lists whatever carries a saving.
