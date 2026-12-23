---
name: performance-budget
description: Performance budget that stops a fast site from getting slow again. Sets limits for page weight, JavaScript, images and Core Web Vitals and fails the build when a change breaks them, with a script that measures a build folder against the budget and a Lighthouse CI setup. Use when asked to set a performance budget, add Lighthouse CI or a speed check to GitHub Actions or another pipeline, prevent performance regressions, keep bundle size under control, or agree speed targets with a team or a client.
metadata:
  version: 1.0.0
---

# Performance budget

Sites do not get slow in one release. They get slow 20 KB at a time, and nobody notices until the report turns red. A budget is a line that a build cannot cross without someone deciding it should.

**Source.** Built from the rule the Rank Arrow team ([rankarrow.com](https://rankarrow.com)) works by. LCP under 2.5 s, INP under 200 ms and CLS under 0.1 on phones, checked in the pipeline, not in a yearly audit.

## Before you start (restate in four lines)
1. Where the site is built and deployed.
2. The numbers today for the main templates.
3. Who may raise a budget, and how that is recorded.
4. Which pages the check should cover.

## Three kinds of budget
| Kind | Example | Good for |
|---|---|---|
| Weight | JavaScript under 300 KB compressed | Stable, quick, catches most regressions |
| Lab timing | LCP under 2.5 s and blocking time under 200 ms in a lab run | Catches what weight misses. Needs several runs |
| Real visitors | LCP, INP and CLS good at the 75th percentile | The real goal. Too slow to block a build, so watch it weekly |

Start with weight. Add lab timing when the pipeline can run a browser.

## A starting budget for a phone, first view
| Measure | Content site | Web app |
|---|---|---|
| JavaScript, compressed | 170 KB | 300 KB |
| CSS, compressed | 50 KB | 100 KB |
| Largest image | 200 KB | 200 KB |
| Fonts | 100 KB | 150 KB |
| Total | 1000 KB | 1600 KB |
| Hosts other than your own | 3 | 5 |
| Lab LCP | 2.5 s | 2.5 s |
| Lab blocking time | 200 ms | 200 ms |
| Lab CLS | 0.1 | 0.1 |

When the site is already under a line, set the budget at today's number plus ten percent. When it is over, set the target and a date, and tighten step by step.

## The budget script
```
python scripts/budget_check.py dist
python scripts/budget_check.py dist --init
python scripts/budget_check.py dist --budget budget.json
```
It measures a build folder. Scripts, styles and HTML after gzip, images and fonts as they are. With `--init` it writes `budget.json` from today's sizes plus ten percent. With `--budget` it compares and exits with code 1 when a line is crossed. Standard library only. Real output, the heavy demo page measured against the budget of the fixed one.

```
      measure                now KB  budget KB  detail
ok    js_kb                     0.2          1  1 files
ok    largest_js_kb             0.2          1  app.js
ok    css_kb                    0.7          1  2 files
      largest_css_kb            0.4             styles.css
      html_kb                   1.1             1 files
OVER  image_kb                585.8         18  2 files
OVER  largest_image_kb        370.2         14  beans.png
ok    font_kb                   0.0          1  0 files
OVER  total_kb                587.8         21

Over budget on image_kb, largest_image_kb, total_kb. Shrink it, or raise the budget on purpose and say why in the commit.
```

## In the pipeline
Copy the script into your repository, for example to `tools/budget_check.py`, and commit `budget.json` next to it.
```yaml
name: performance
on: [pull_request]
jobs:
  budget:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v4
      - uses: actions/setup-node@v4
        with:
          node-version: 22
      - run: npm ci && npm run build
      - run: python tools/budget_check.py dist --budget budget.json
      - run: npx @lhci/cli autorun
```
Lab timing with Lighthouse CI, in `lighthouserc.json`.
```json
{
  "ci": {
    "collect": {
      "startServerCommand": "npm run start",
      "url": ["http://localhost:3000/", "http://localhost:3000/pricing"],
      "numberOfRuns": 3
    },
    "assert": {
      "assertions": {
        "largest-contentful-paint": ["error", {"maxNumericValue": 2500}],
        "total-blocking-time": ["error", {"maxNumericValue": 200}],
        "cumulative-layout-shift": ["error", {"maxNumericValue": 0.1}],
        "categories:performance": ["warn", {"minScore": 0.9}]
      }
    },
    "upload": {"target": "filesystem", "outputDir": "./lhci-reports"}
  }
}
```
Three runs smooth out the noise. Keep the reports as build artifacts, so a failed check can be read.

## What a build cannot see
Marketing tags are added in the tag manager without a release. Run the lab check on the live site once a week on a schedule, and watch real visitor numbers with `core-web-vitals-report` or `real-user-monitoring`.

## Rules that matter
- The budget file lives in the repository. Everyone can see the line.
- A breach fails the pull request. A warning that nobody reads is not a budget.
- Raising a budget is a commit of its own, with the reason in the message.
- Set lab limits with a margin. A check that fails at random gets switched off.
- Review the numbers every quarter. Tighten what has room.

## Output format
1. The numbers today per template.
2. The budget table and how each line was chosen.
3. The files added. Budget file, script, pipeline step, Lighthouse CI config.
4. A test run that passes and one that fails on purpose.
5. Who may raise a budget and how.
6. The weekly check for what the build cannot see.

## Related skills
`javascript-bundle-size` and `image-optimization` when a line is crossed. `lighthouse-report` to read a failed lab run. `speed-regression-check` when something got through anyway.

## Limits
Say what was run and what was only written. A pipeline file that has not run once is a draft.
