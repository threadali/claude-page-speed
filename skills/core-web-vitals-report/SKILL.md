---
name: core-web-vitals-report
description: Core Web Vitals check that says whether a site passes LCP, INP and CLS with real visitor (field) data, which pages fail and why lab and field numbers disagree. Reads the Chrome UX Report (CrUX), PageSpeed Insights field data and the Search Console Core Web Vitals report at the 75th percentile, on phones and desktops, and includes a script that rates the numbers and says what to fix first. Use when asked whether a site passes Core Web Vitals, to check LCP, INP or CLS, to read CrUX or field data, why Search Console shows poor or needs improvement URLs, or why a lab score and real visitor data differ.
metadata:
  version: 1.0.0
---

# Core Web Vitals report

Core Web Vitals are three numbers taken from real visits. This skill reads them from the right source, says pass or fail without hedging and points each failing number at the skill that fixes it.

**Source.** Built from the way the Rank Arrow team ([rankarrow.com](https://rankarrow.com)) reports Core Web Vitals to clients. Real visitors first, one verdict, no score worship.

## The pass lines
| Metric | What the visitor feels | Good | Poor |
|---|---|---|---|
| LCP, Largest Contentful Paint | How long until the main content shows | 2.5 s or less | Over 4.0 s |
| INP, Interaction to Next Paint | How fast the page reacts to a tap, click or key | 200 ms or less | Over 500 ms |
| CLS, Cumulative Layout Shift | How much the page jumps | 0.1 or less | Over 0.25 |
| TTFB, Time to First Byte (helper) | How long the server takes to answer | 0.8 s or less | Over 1.8 s |
| FCP, First Contentful Paint (helper) | How long until anything shows | 1.8 s or less | Over 3.0 s |

A page passes when LCP, INP and CLS are all good at the 75th percentile of visits over the last 28 days. Phones and desktops are judged apart. INP can be missing on pages where few people interact, and the page can still pass.

## Where the numbers come from
| Source | Gives you | Use it for |
|---|---|---|
| PageSpeed Insights, top section | Page and whole site numbers for phone or desktop | A quick check of one address |
| Chrome UX Report API | The same data as JSON, plus the parts of LCP | Many pages, scripts, competitors |
| Chrome UX Report History API | Weekly points for about six months | Trends and dating a change |
| Search Console, Core Web Vitals report | Groups of similar pages rated by their worst metric | Finding which templates fail |
| Your own monitoring | Every visit, every browser you measure | Pages with little traffic, and causes |

The Chrome UX Report only holds pages and sites with enough Chrome visits. When a page has too few, PageSpeed Insights falls back to the whole site. Always say which one you are reading.

```
curl -s "https://chromeuxreport.googleapis.com/v1/records:queryRecord?key=$CRUX_API_KEY" \
  -H "Content-Type: application/json" \
  -d '{"url": "https://example.com/pricing", "formFactor": "PHONE"}' > crux.json
```
Swap `url` for `origin` to read the whole site. The key is free from a Google Cloud project. Keep it in an environment variable and never paste it into a file.

## The method
1. Read the whole site on phones, then on desktops.
2. Read the top pages of each template. Home, category, product or article, landing page.
3. Rate every number with the script.
4. Read the trend. A number that is good but rising needs attention before it fails.
5. Group failing pages by template. One template fix repairs hundreds of addresses.
6. Send each failing metric to its skill, worst first.

## The verdict script
```
python scripts/vitals_verdict.py --lcp 3100 --inp 180 --cls 0.02 --ttfb 1400
python scripts/vitals_verdict.py --file crux.json
```
It accepts numbers by hand, a saved Chrome UX Report answer or a saved PageSpeed Insights answer. Times are in milliseconds. Real output for the first line.

```
Core Web Vitals assessment: FAILED
Data: numbers given by hand

        p75        rating             good up to   over by
  LCP   3100 ms    needs improvement  2500 ms      24%
  INP   180 ms     good               200 ms       -
  CLS   0.02       good               0.1          -
  TTFB  1400 ms    needs improvement  800 ms       75%

What to do first
  1. The server takes 45% of the LCP time. Start with server-response-time, because no front end fix can win that back.
  2. LCP is 24% over the good line. Use the fix-lcp skill.
TTFB and FCP are not Core Web Vitals. They explain a slow LCP.
```

## Why lab and real numbers disagree
| Reason | Effect |
|---|---|
| Real phones and networks vary, the lab uses one slow profile | Lab LCP is often worse than real LCP on sites with wealthy audiences, and better on sites with slow devices |
| The lab never taps anything | INP exists only for real visits. Lab blocking time is a stand in |
| The lab stops after load | Real CLS counts jumps while scrolling and using the page |
| Returning visitors have files cached | Real visits can be faster than a cold lab run |
| Back and forward cache and prerendered pages | Real visits can be near instant |
| Cookie banners, login states, A/B tests | The lab and the visitor may see different pages |

## Rules that matter
- The 75th percentile is the number. Averages hide the slow quarter of visits.
- The window is 28 days and it rolls. A fix shipped today shows fully in four weeks. Say this before anyone expects a jump tomorrow.
- Search Console validation can also take up to 28 days.
- A page with no data has not failed. It has too few visits to judge. Measure it yourself with `real-user-monitoring`.
- Core Web Vitals are one part of how Google judges page experience. They help most when pages are otherwise close. Never promise a ranking gain from a pass.

## Output format
1. Verdict per device. Passed, failed or not enough data.
2. A table with metric, 75th percentile, rating, pass line and source, for the site and each template.
3. The trend over the last months in one line per metric.
4. Failing templates with example addresses.
5. What to fix first and the skill to use.
6. The date the next reading will show the change.

## Related skills
`fix-lcp`, `fix-inp` and `fix-cls` for each failing metric. `server-response-time` when the server eats the LCP time. `real-user-monitoring` when there is too little public data. `speed-report` to hand the result to a client.

## Limits
Say the source, the dates, the device and whether the data is for the page or the whole site. Public data covers Chrome only. The script was tested on hand typed numbers and on a file shaped like the documented API answer.
