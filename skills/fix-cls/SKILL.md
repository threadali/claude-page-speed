---
name: fix-cls
description: CLS fix for layout shift. Records every Cumulative Layout Shift on a page, names the element that moved and fixes the cause, from images and embeds without reserved space to late banners, ads, web fonts and content inserted above what the visitor is reading. Use when CLS is over 0.1, PageSpeed Insights flags Cumulative Layout Shift or layout shift culprits, content jumps or buttons move while the page loads, or when asked to fix, improve or reduce CLS or layout shift.
metadata:
  version: 1.0.0
---

# Fix CLS

A layout shift is anything that moves after the visitor has seen it. The button that slides away just before the tap. This skill records each shift, finds what pushed it and fixes the cause.

**Source.** Built from the layout shift work the Rank Arrow team ([rankarrow.com](https://rankarrow.com)) does on client sites. Half the shifts we find happen after the page has loaded, where a lab test never looks.

## Before you start (restate in four lines)
1. The page, the device and the CLS today, with its source.
2. Whether the jump happens during load, while scrolling or after a tap.
3. What loads late on the page. Ads, banners, embeds, reviews, personalised blocks.
4. What you may change.

## How it is scored
Each shift scores the share of the screen that moved times the distance it moved. Shifts close together are grouped, and CLS is the worst group. Shifts within half a second of a tap or a key press do not count. Real visitor CLS covers the whole visit. A lab run covers the load only, so it often reads lower.

## Step 1. Record the shifts
```js
new PerformanceObserver((list) => {
  for (const e of list.getEntries()) {
    if (e.hadRecentInput) continue;
    console.log(e.value.toFixed(4), Math.round(e.startTime), 'ms', e.sources.map((s) => s.node));
  }
}).observe({type: 'layout-shift', buffered: true});
```
Run it with the cache off and the network slowed, at phone width and at desktop width. Then scroll slowly to the bottom, open the menu, accept the cookie banner and wait for late content. Write down each shift, its size and the element.

## Step 2. Match the cause
| What you see | Cause | Fix |
|---|---|---|
| Text jumps down when an image arrives | Image without dimensions | Add `width` and `height` attributes and `height: auto` in CSS |
| A gap opens for an ad, a video or a map | Embed without reserved space | Give the container the final size with `aspect-ratio` or `min-height`. Do not collapse it when empty |
| Everything moves down on the first visit | Cookie or promo banner inserted at the top | Lay it over the page with fixed or sticky position, or reserve its space in the HTML |
| Text reflows a moment after it appears | The web font replaces the fallback font | Match the fallback metrics. Use `web-font-loading` |
| A block appears and pushes content | Reviews, related products or notices added by script | Reserve a placeholder of the final size, or insert below the visible area |
| The layout snaps after a moment | A stylesheet that loads late changes the layout | Put the rules for the first screen in the first stylesheet |
| A carousel grows when it starts | The slider sets its height by script | Give the first slide a fixed ratio in CSS |
| Server HTML is replaced by a different layout | Hydration renders something else than the server did | Render the same markup on both sides |
| An element slides into place | Animation of `top`, `left`, `height` or `margin` | Animate `transform` |
| The header changes height on scroll | Sticky header resizing | Keep its box the same and scale the inside |

Reserving space, in code.
```html
<img src="team.webp" width="800" height="600" alt="The team" loading="lazy">
<div class="ad-slot" style="min-height: 250px"></div>
<div class="video" style="aspect-ratio: 16 / 9"><!-- embed goes here --></div>
```

## Step 3. Loading states that do not move
A placeholder is only useful when it has the size of the content that replaces it. Build skeleton blocks from the final layout, with the same height, and swap the content in place. A spinner that is replaced by a tall block is a layout shift with extra steps.

## Rules that matter
- Fix the cause. Hiding overflow or fading the page in only hides the symptom.
- Reserve the real size. A placeholder of the wrong height still shifts.
- Never insert content above what the visitor is reading, unless they asked for it with a tap.
- A shift right after a tap is fine only when it is the direct answer to that tap.
- Check both widths. A fix at desktop width often leaves the phone layout shifting.

## Check your work
Record again under the same conditions and compare the list. Every shift you fixed is gone and no new one appeared. Then read real visitor CLS four weeks after the release, because late and scroll shifts only show there.

## Output format
1. The list of shifts before. Size, time, element, cause, at each width.
2. The fix for each, with the changed markup or CSS.
3. The list after.
4. Shifts that could not be fixed here and who owns them, such as an ad network.
5. The date to read real visitor data.

## Related skills
`web-font-loading` for font swaps. `image-optimization` for image markup. `video-and-embeds` for embeds. `smooth-animations` for motion that moves layout.

## Limits
Say which widths, which pages and which interactions you recorded. Shifts on pages or states you did not open are unknown.
