---
name: fix-lcp
description: LCP fix for a slow Largest Contentful Paint. Finds the LCP element, splits its time into four parts and fixes the largest part first, from slow server response and a hero image found late to render blocking files and client side rendering. Use when LCP is over 2.5 seconds, PageSpeed Insights or Search Console flags Largest Contentful Paint, the hero image or the headline shows late, or when asked to fix, improve, reduce or optimize LCP.
metadata:
  version: 1.0.0
---

# Fix LCP

LCP is the moment the largest thing on the first screen appears. It is usually the hero image or the headline. This skill finds that element, measures where its time goes and fixes the biggest part first.

**Source.** Built from the LCP fixes the Rank Arrow team ([rankarrow.com](https://rankarrow.com)) ships on client sites. Most slow LCPs we meet come from an image the browser found too late, not from an image that was too heavy.

## Before you start (restate in four lines)
1. The page and the device. LCP elements differ between phone and desktop.
2. The number today and its source. Real visitors or a lab run.
3. What the LCP element is, if known.
4. What you may change. The template, the server, the build.

## Step 1. Find the element
PageSpeed Insights and Lighthouse name it. In the browser, paste this in the console and reload.
```js
new PerformanceObserver((list) => {
  const e = list.getEntries().at(-1);
  console.log('LCP', Math.round(e.startTime), 'ms', e.element, e.url || '(text)');
}).observe({type: 'largest-contentful-paint', buffered: true});
```
Check it at phone width. A cookie banner or a popup can be the LCP element on a first visit.

## Step 2. Split the time into four parts
| Part | What it is | Healthy | When it is too long |
|---|---|---|---|
| Time to first byte | Until the first byte of HTML arrives | About 40 percent, under 800 ms | Use `server-response-time` |
| Load delay | From first byte until the browser starts to fetch the image | Under 10 percent | The browser found the image late. See step 3 |
| Load time | Downloading the image | About 40 percent | The file is too big or far away. Use `image-optimization` |
| Render delay | From download finished until it is painted | Under 10 percent | Something blocks rendering. See step 4 |

The Chrome DevTools Performance panel and PageSpeed Insights show these four parts. For a text LCP the two middle parts are zero, so the time is server response plus render delay.

## Step 3. Make the image easy to find
The browser scans the HTML for images before it runs anything. An image it cannot see there starts late.

| Cause | Fix |
|---|---|
| The hero is lazy loaded, often by a plugin that lazy loads every image | Remove `loading="lazy"` from it and exclude it in the plugin |
| The hero is a CSS background | Use a real `img` tag, or preload it |
| The hero is added by a slider or other JavaScript | Put the first slide in the HTML |
| The source sits in `data-src` for a lazy load library | Use a real `src` for the hero |
| It loads at normal priority behind other files | Add `fetchpriority="high"` |

The markup that works.
```html
<img src="/img/hero-800.avif"
     srcset="/img/hero-800.avif 800w, /img/hero-1600.avif 1600w"
     sizes="100vw" width="1600" height="900" alt="Fresh roasted coffee beans"
     fetchpriority="high">
```
When it has to stay a background image, preload it.
```html
<link rel="preload" as="image" href="/img/hero-800.avif"
      imagesrcset="/img/hero-800.avif 800w, /img/hero-1600.avif 1600w"
      imagesizes="100vw" fetchpriority="high">
```

## Step 4. Remove what delays the paint
| Cause | Fix |
|---|---|
| Stylesheets and scripts in the head | Use `render-blocking-resources` |
| The headline waits for a web font | Use `web-font-loading` |
| The page is built in the browser, so content appears after the script runs | Render on the server or prebuild the page |
| An A/B testing snippet hides the page until it loads | Shorten its timeout, or run the test on the server |
| Long tasks keep the main thread busy | Use `fix-inp` and `javascript-bundle-size` |
| Redirects before the page | Link to the final address |

## Example of the reasoning
The numbers are made up to show the method. A product page had a real visitor LCP of 4.1 s on phones. The four parts were 0.6 s server, 1.9 s load delay, 1.1 s load time and 0.5 s render delay. The image was not too heavy. The browser waited 1.9 s before it even asked for it, because a slider script inserted it. Putting the first slide in the HTML with high priority was the whole fix. Compressing the image first would have saved a fraction of that.

## Rules that matter
- Never lazy load the LCP image.
- One image per page gets high priority. Mark five and none of them has it.
- Preload one or two files at most. Every preload pushes something else back.
- Fix the largest part first. Do not tune the image when the server takes two seconds.
- Do not shrink or hide the element to move LCP to something smaller. The visitor still waits.
- Width and height stay on the image, or you trade LCP for layout shift.

## Check your work
Run the lab test three times. The LCP element is the same one, the part you worked on shrank and nothing else grew. Then read real visitor data four weeks after the release.

## Output format
1. The LCP element on phone and desktop, with the address of the image if it is one.
2. The four parts in milliseconds and percent, before.
3. The cause and the fix, with the changed markup or setting.
4. The four parts after.
5. What still stands between the page and 2.5 s.
6. The date to read real visitor data.

## Related skills
`image-optimization` for a heavy image. `server-response-time` for a slow first byte. `render-blocking-resources` and `web-font-loading` for render delay. `core-web-vitals-report` to confirm with real visitors.

## Limits
Say whether the numbers are from a lab run or real visitors and on which device. A lab run cannot see what a logged in or returning visitor sees.
