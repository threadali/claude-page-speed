---
name: speed-regression-check
description: Speed regression check that finds what made a website slower by matching the date the numbers moved with what shipped, then proving the cause with a before and after test. Use when a site or page suddenly got slower, the PageSpeed or Lighthouse score dropped, Core Web Vitals went from good to poor, Search Console reports new poor URLs, or speed fell after a deploy, a redesign, a plugin or theme update, a new marketing tag or a hosting change.
metadata:
  version: 1.0.0
---

# Speed regression check

A site that was fast last month and is slow today did not rot. Something changed. This skill finds the change, proves it and puts a guard in place so it cannot come back unnoticed.

**Source.** Built from the regressions the Rank Arrow team ([rankarrow.com](https://rankarrow.com)) has traced on client sites. The cause is a marketing tag or an image more often than it is code.

## Before you start (restate in four lines)
1. What got worse. Which metric, on which device, on which pages.
2. Who noticed and where. A lab score, Search Console, your own monitoring or a complaint.
3. When it was last known to be good.
4. What you can reach. The code history, the CMS, the tag manager, the hosting panel.

## The method
1. **Check it is real.** One lab run proves nothing, since scores swing by five points between runs. Use real visitor data by week, or five lab runs before and after.
2. **Date it.** Find the week the 75th percentile started to move. The public data is a 28 day rolling window, so a sudden change looks like a four week ramp. The start of the ramp is the date.
3. **List what changed near that date.** Use the table below. Ask the marketing team too. Tags are added without a deploy.
4. **Narrow by metric.** Each metric has its usual suspects.
5. **Prove it.** Test the page with and without the suspect, five runs each, and compare the middle runs.
6. **Fix or roll back**, then add a guard with `performance-budget`.

## Where changes hide
| Place | What to look for |
|---|---|
| Code history | Deploys in the window, new dependencies, a changed build setting |
| CMS | Plugin, theme or app updates and installs, a new page builder section |
| Tag manager | Published versions in the window, new tags, changed triggers |
| Content | A new hero image or video, a carousel, an embed, a popup |
| Hosting and CDN | A plan change, a new cache rule, a purge, a moved region, an expired setting |
| Traffic | A campaign that brought slower phones, far away countries or pages that bypass the cache |
| The browser | Rarely, the way a metric is measured changes. Check the browser release notes last |

A change in who visits is not a regression in the site. Split the numbers by country and device before you blame the code.

## Usual suspects by metric
| Metric got worse | Look for |
|---|---|
| LCP | A new or heavier main image, lazy loading switched on for it, a new blocking script or stylesheet, a slower server response, tracking parameters that bypass the page cache |
| INP | A new third party tag, a larger script bundle, a consent banner, a new widget that runs on every tap |
| CLS | A banner or notice inserted at the top, ad slots, a font change, images without sizes, a late loading embed |
| TTFB | Page cache off or bypassed, a new cookie on every response, a slow query, a host change |

## Prove it
- Block the suspect and test again. In Chrome DevTools use request blocking on the script address or the whole host.
- Or compare two versions. Run the old commit and the new one on the same machine. The page check script in the `page-speed-audit` skill prints its numbers as JSON with `--json`. Save one output before a release and one after, and compare them for new hosts, more scripts and grown weight.
- When the list of commits is long, search it by halves.
```
git bisect start HEAD v2.3.0
git bisect run ./check-speed.sh
```
The check script builds the site, runs Lighthouse three times and exits with 1 when the middle LCP or blocking time is over your line.

## Rules that matter
- No cause without a before and after test. A date match is a lead, not proof.
- Change one thing per test.
- Rolling back is a fine first move when revenue is bleeding. Find the cause after.
- Removing a tag or a plugin needs the yes of whoever asked for it. Pause it first where the tool allows.
- Close with a guard. A regression that was found by luck will come back.

## Output format
1. What got worse, by how much and since when, with the source of the numbers.
2. The timeline of changes in the window.
3. Suspects ranked, with the evidence for and against each.
4. The proof test and its numbers, before and after.
5. The fix or the rollback, and who has to approve it.
6. The guard that will catch it next time.

## Related skills
`core-web-vitals-report` for the weekly numbers. `real-user-monitoring` for causes by element. `third-party-scripts` when a tag is the cause. `performance-budget` for the guard.

## Limits
Say which sources you could read and which you could not. Without access to the tag manager or the hosting panel, the list of changes is incomplete, and the report must say so.
