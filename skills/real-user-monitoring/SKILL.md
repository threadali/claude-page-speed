---
name: real-user-monitoring
description: Real user monitoring (RUM) setup that measures Core Web Vitals from your own visitors with the web-vitals JavaScript library and names the slow element, the slow interaction and the script behind it. Sends the data to Google Analytics 4 or your own endpoint. Use when asked to set up real user monitoring or RUM, track Core Web Vitals in GA4, find which element or interaction causes a poor LCP, INP or CLS for real visitors, or measure page speed on a site with too little traffic for Chrome UX Report data.
metadata:
  version: 1.0.0
---

# Real user monitoring

Public data tells you a page is slow. Your own measurements tell you which element, which tap and which script. This skill sets that up in an afternoon.

**Source.** Built from the monitoring the Rank Arrow team ([rankarrow.com](https://rankarrow.com)) sets up when public data is too thin or too vague to act on.

## Before you start (restate in four lines)
1. Where the data goes. Google Analytics 4, or an endpoint you own.
2. How the site is built. A bundler with npm, or plain script tags.
3. The consent rules. Whether performance data needs consent where the visitors live.
4. Traffic. Above about a hundred thousand page views a day, plan to sample.

## The method
1. Add the library with attribution. The attribution build adds the cause to each number.
2. Send each metric once, with the page, the device type and the cause.
3. Store or forward it.
4. Report the 75th percentile per page template and device, by week.
5. Read the causes for the worst template and hand them to the fixing skill.

## The code
```js
import {onCLS, onINP, onLCP, onFCP, onTTFB} from 'web-vitals/attribution';

function send(metric) {
  const a = metric.attribution || {};
  const cause =
    metric.name === 'LCP' ? {el: a.target || a.element, url: a.url, ttfb: a.timeToFirstByte, loadDelay: a.resourceLoadDelay, loadTime: a.resourceLoadDuration, renderDelay: a.elementRenderDelay}
    : metric.name === 'INP' ? {el: a.interactionTarget, type: a.interactionType, inputDelay: a.inputDelay, processing: a.processingDuration, presentation: a.presentationDelay, state: a.loadState}
    : metric.name === 'CLS' ? {el: a.largestShiftTarget, at: a.largestShiftTime, state: a.loadState}
    : {};
  const body = JSON.stringify({
    name: metric.name, value: metric.value, rating: metric.rating, id: metric.id,
    nav: metric.navigationType, page: location.pathname,
    wide: matchMedia('(min-width: 768px)').matches, cause,
  });
  if (!navigator.sendBeacon('/vitals', body)) fetch('/vitals', {method: 'POST', body, keepalive: true});
}

onLCP(send); onINP(send); onCLS(send); onFCP(send); onTTFB(send);
```
Install it with `npm install web-vitals`. Load it with `defer` or after the page is interactive. It weighs a few KB and must never slow the page it measures.

For Google Analytics 4, keep the `a` and `cause` statements in `send`. Replace only the `body` statement and the `sendBeacon` line with one event per metric.
```js
gtag('event', metric.name, {
  value: metric.delta, metric_id: metric.id, metric_value: metric.value,
  metric_rating: metric.rating, debug_target: cause.el || '(none)',
});
```
Register `metric_rating` and `debug_target` as custom dimensions, and read the 75th percentile from the BigQuery export. The standard reports only show sums and averages.

## What to read first
| Metric fails | Look at | Then use |
|---|---|---|
| LCP | Which of the four parts is largest, and which element | `fix-lcp` |
| INP | The element people tap, the part that is slow, whether it happens during load | `fix-inp` |
| CLS | The element that moved and when | `fix-cls` |
| TTFB | Which pages and countries | `server-response-time` |

Split every number by page template, device type, country and navigation type. A whole site number hides the template that fails.

## Rules that matter
- Report the 75th percentile. Never the average.
- Use `metric.id` to keep one final value per page view. CLS and INP report more than once as they grow.
- INP is only sent when someone interacts. Pages nobody taps send nothing, and that is correct.
- Send element selectors only. Never send text content, form values or anything that could name a person.
- Follow the consent setting already on the site. If analytics waits for consent, so does this.
- Recent versions of the main browsers report LCP and INP. CLS still comes from Chromium browsers only. Older browsers send nothing, so say which browsers your numbers cover.
- Sample on busy sites. One visit in ten is plenty for a weekly percentile.

## Output format
1. The snippet as added, the file it lives in and how it is loaded.
2. Where the data lands and how to query the 75th percentile.
3. A first reading. Metric by template and device, with the number of visits behind each.
4. The top cause for each failing metric.
5. What is not covered. Browsers, consent refusals, sampled traffic.

## Related skills
`core-web-vitals-report` for the public numbers to compare with. `fix-lcp`, `fix-inp` and `fix-cls` to act on the causes. `speed-regression-check` when a number moves.

## Limits
Field names in the attribution object changed between major versions of the library. Check the version you install. Say that the snippet was written for the current major version and was not run against your site unless it was.
