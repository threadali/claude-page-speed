---
name: render-blocking-resources
description: Render blocking resources fix that gets the first paint on screen sooner. Finds the stylesheets and scripts that block rendering, defers scripts, inlines the small critical part of the CSS, loads the rest without blocking and removes CSS nobody uses. Use when PageSpeed Insights says eliminate render blocking resources, flags render blocking requests or reduce unused CSS, First Contentful Paint is slow, the page stays white before it shows, or when asked for critical CSS, to defer or async scripts, or to remove unused CSS.
metadata:
  version: 1.0.0
---

# Render blocking resources

The browser paints nothing until every blocking stylesheet and script in the head has arrived and run. This skill finds them and clears the path to the first paint.

**Source.** Built from the front end rules the Rank Arrow team ([rankarrow.com](https://rankarrow.com)) follows on the sites we build. Nothing in the head that the first screen does not need.

## Before you start (restate in four lines)
1. The page and its First Contentful Paint today.
2. What sits in the head. Stylesheets, scripts and where each comes from.
3. How the CSS is built. One file, per plugin, a framework.
4. What you may change. Templates, the build, plugin settings.

## What blocks
| Thing | Blocks |
|---|---|
| A stylesheet link in the head whose media matches | Painting, until it has loaded |
| A script with a source and no `defer`, `async` or module type | Reading the HTML, until it has loaded and run |
| An `@import` inside a stylesheet | Painting, one extra round trip per level |
| A blocking file on another host | All of the above plus a new connection |

Lighthouse lists them. The Coverage tab in Chrome DevTools shows how much of each file was used during load.

## Fix in this order
1. **Scripts first.** It is the cheapest win.
   | Attribute | Download | Runs | Order kept |
   |---|---|---|---|
   | none | Blocks | At once | Yes |
   | `async` | In parallel | As soon as it arrives | No |
   | `defer` | In parallel | After the HTML is read | Yes |
   | `type="module"` | In parallel | After the HTML is read | Yes |

   Use `defer` for your own scripts and `async` for independent outside ones. An inline script that needs a deferred library must wait for it too.
2. **Remove files the page does not use.** Slider styles on pages without a slider, an icon font for three icons, a form plugin on every page. Load each only on the templates that need it.
3. **Cut unused CSS.** Build tools can drop rules that no template uses. Keep a list of class names that scripts add later, or they will be dropped too.
4. **Bring outside files home.** A stylesheet from another host costs a connection before the first paint. Host it with the site.
5. **No `@import` in CSS.** Let the build merge the files.
6. **Split by media.** A print stylesheet with `media="print"` does not block.
7. **Critical CSS, when the stylesheet is large.** Put the rules for the first screen inline and load the full file without blocking.
   ```html
   <style>/* the rules the first screen needs, under about 14 KB */</style>
   <link rel="preload" href="/css/site.css" as="style" onload="this.onload=null;this.rel='stylesheet'">
   <noscript><link rel="stylesheet" href="/css/site.css"></noscript>
   ```
8. **Compress and cache** what remains. Use `cdn-and-compression` and `cache-headers`.

## When to leave the stylesheet alone
One stylesheet on your own host, under about 50 KB compressed, is fine as it is. Critical CSS adds a build step and a new way to break the page. Use it when the stylesheet is large or the first paint is clearly late, not by habit.

## Example
Before, from the demo page in this repo.
```html
<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Inter:wght@400;600;700">
<link rel="stylesheet" href="https://cdnjs.cloudflare.com/ajax/libs/font-awesome/6.5.1/css/all.min.css">
<link rel="stylesheet" href="styles.css">
<link rel="stylesheet" href="slider.css">
<script src="https://code.jquery.com/jquery-3.7.1.min.js"></script>
<script src="app.js"></script>
```
After.
```html
<link rel="stylesheet" href="styles.css">
<script src="app.js" defer></script>
```
Four blocking stylesheets and seven blocking scripts became one stylesheet and no blocking script. The slider styles were unused, the icon font was replaced, the font moved to the system stack and the script no longer needed the library.

## Rules that matter
- After any CSS change, load each template at phone and desktop width and look for a flash of unstyled content and for layout shift.
- Critical CSS that misses a rule makes the page jump. Generate it per template and test it.
- Do not inline a whole large stylesheet. It is then downloaded again with every page.
- Do not defer a script the first screen cannot render without, unless the server sends that screen as HTML.
- Removing a file that a plugin loads needs a check on every template that plugin serves.

## Output format
1. The blocking list before. File, host, size, used share.
2. Each change and why it is safe.
3. The blocking list after.
4. First Contentful Paint and LCP before and after, with the number of runs.
5. Templates and widths you looked at for flashes and jumps.

## Related skills
`web-font-loading` for font stylesheets. `javascript-bundle-size` for the scripts themselves. `third-party-scripts` for outside tags. `fix-lcp` when the main element still shows late.

## Limits
Say which templates you checked. A rule that looks unused on five pages can be the one a sixth page depends on.
