---
name: fix-inp
description: INP fix for a slow Interaction to Next Paint. Finds the slow tap, click or key press, splits it into input delay, processing time and presentation delay and fixes the part that costs most, from long tasks and heavy event handlers to large DOM updates and third party scripts. Use when INP is over 200 milliseconds, PageSpeed Insights flags Interaction to Next Paint, Total Blocking Time or main thread work, the page feels laggy or frozen after a click, or when asked to fix, improve, reduce or optimize INP.
metadata:
  version: 1.0.0
---

# Fix INP

INP measures how long the page takes to show something after a tap, a click or a key press. It reports close to the slowest interaction of the whole visit. This skill finds that interaction and removes what holds it up.

**Source.** Built from the INP work the Rank Arrow team ([rankarrow.com](https://rankarrow.com)) does on client sites, where marketing tags and oversized menus cause more slow taps than application code does.

## Before you start (restate in four lines)
1. The page, the device and the INP today, with its source.
2. Which interaction is slow, if known. Menu, filter, add to cart, search box, accordion.
3. The stack. Plain scripts, React, Vue, a page builder.
4. What you may change. Your code, the tag manager, both.

## Step 1. Find the slow interaction
Public data gives the number and nothing else. To find the interaction use one of these.
- Your own monitoring. `real-user-monitoring` records the element and the slow part.
- Chrome DevTools, Performance panel, with CPU slowed four times. Record, use the page as a visitor would and read the Interactions track.
- This snippet, which logs slow frames and the scripts inside them.
```js
new PerformanceObserver((list) => {
  for (const e of list.getEntries()) {
    if (e.duration < 100) continue;
    console.log(Math.round(e.duration), 'ms frame',
      e.scripts.map((s) => `${Math.round(s.duration)} ms ${s.invoker} ${s.sourceURL}`));
  }
}).observe({type: 'long-animation-frame', buffered: true});
```
Test taps during load and after load. Many slow interactions only happen while the page is still starting up.

## Step 2. See which part is slow
| Part | What it is | Usual cause | Fix |
|---|---|---|---|
| Input delay | From the tap until your handler starts | The main thread is busy with other work, such as startup scripts, hydration, tags, timers | Break up long tasks, load less at startup, delay third party scripts |
| Processing | Your event handlers running | Heavy handlers, a state change that redraws half the page, reading layout after writing styles | Show the change first, then yield. Do less per event |
| Presentation delay | From handlers done until the next frame is painted | A very large DOM, costly styles and layout, many nodes changed | Shrink the DOM, change fewer nodes, render long lists in windows |

## Step 3. Apply the fix that fits
Show feedback first, then give the browser a chance to paint, then do the slow work.
```js
function yieldToMain() {
  if (globalThis.scheduler?.yield) return scheduler.yield();
  return new Promise((resolve) => setTimeout(resolve, 0));
}

button.addEventListener('click', async () => {
  button.classList.add('is-loading');   // the visible change
  await yieldToMain();                  // the browser paints here
  await applyFilters();                 // the slow part
});
```

| Finding | Fix |
|---|---|
| A tag manager fires many tags on every click | Trim the tags and move them to fire after the page has responded. Use `third-party-scripts` |
| Search or filter runs on every key press | Wait 250 to 300 ms after typing stops, cancel the request in flight and ignore late answers |
| A long list or table redraws | Render only the visible rows once it passes about 100 rows |
| A handler reads sizes after changing styles, in a loop | Read everything first, then write everything |
| One long task of several hundred ms at startup | Split it into chunks and yield between them |
| The whole page hydrates at once | Hydrate parts on demand, or keep static parts as plain HTML |
| A click handler does analytics work before the visual change | Do the visual change first and send analytics when idle |
| Thousands of elements, deep nesting | Cut the DOM. Add `content-visibility: auto` to sections far below the fold |
| Heavy work that touches no DOM | Move it to a web worker |

## Example of the reasoning
The numbers are made up to show the method. A shop had an INP of 380 ms on phones. Monitoring showed the slow element was the size selector on product pages, and the slow part was input delay of 260 ms during load. The handler itself took 30 ms. The main thread was busy with a chat widget and two heatmap scripts that started at page load. Loading those three on first scroll brought input delay under 60 ms. No application code changed.

## Rules that matter
- Fix the interaction people really use, taken from real data. Not the one that looks slow in theory.
- Measure with the CPU slowed. A fast laptop hides the problem.
- Visible feedback within 100 ms, even if the full result takes longer.
- Do not wrap everything in timers. Yield at the points where the visitor is waiting to see something.
- Lab blocking time is a hint. A page can score well in the lab and still have one slow tap.

## Check your work
Repeat the same interaction with the same slowdown and compare the milliseconds. Then read real visitor INP four weeks after the release.

## Output format
1. The slow interaction, the element and the page.
2. The three parts in milliseconds, before.
3. The script or task responsible, with its source.
4. The fix, with the changed code or setting.
5. The three parts after.
6. What remains and the date to read real visitor data.

## Related skills
`third-party-scripts` when tags are the cause. `javascript-bundle-size` when there is too much script. `nextjs-react-performance` for hydration and redraw problems. `smooth-animations` when the lag is in motion, not in response.

## Limits
Say whether the interaction was found in real data or reproduced by hand, and on what device speed. An interaction you did not test is not known to be fast.
