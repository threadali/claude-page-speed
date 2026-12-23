---
name: web-font-loading
description: Web font loading without invisible text, layout jumps or wasted downloads. Self hosts WOFF2 files, trims them to the characters and weights in use, preloads only what the first screen needs, sets font-display and matches the fallback font so nothing moves on swap. Use when text flashes or stays invisible while a page loads, PageSpeed Insights flags font display or says ensure text remains visible during webfont load, Google Fonts slows the page, or when asked to optimize, preload, subset or self host fonts.
metadata:
  version: 1.0.0
---

# Web font loading

A web font can delay the headline, shift the page when it arrives and cost more bytes than the stylesheet. This skill keeps the brand font and removes all three problems.

**Source.** Built from the font setup the Rank Arrow team ([rankarrow.com](https://rankarrow.com)) uses on the sites we build. Few files, hosted with the site, with a fallback that takes the same space.

## Before you start (restate in four lines)
1. Which fonts load today and from where. Read the Font filter in the browser network panel.
2. Which weights and styles the design really uses.
3. Which languages the site is written in.
4. The font licence. Some licences do not allow self hosting or cutting the file down.

## The budget
| Measure | Aim for |
|---|---|
| Families | Two at most |
| Font files on the first screen | Four at most |
| Size per file | Under 50 KB as WOFF2 for a Latin subset |
| Preloaded fonts | One or two |

## The method
1. **List what loads.** File, weight, size, host. Compare with what the stylesheet uses.
2. **Drop what is unused.** Extra weights and italics nobody sees. When three or more weights of one family remain, one variable font is usually smaller.
3. **Host the files with the site** as WOFF2 only. Browsers keep a separate cache per site, so a shared font host no longer saves a download. It only adds two connections.
4. **Cut the character set** to the languages you publish in.
   ```
   pyftsubset Inter.ttf --flavor=woff2 --layout-features="*" --output-file=inter-latin.woff2 --unicodes="U+0000-00FF,U+0131,U+0152-0153,U+2000-206F,U+20AC,U+2122"
   ```
5. **Declare the font** with a display rule and a matched fallback.
6. **Preload** the one or two files used on the first screen.
7. **Check** on a slow connection that text shows at once and nothing moves.

## The code
```css
@font-face {
  font-family: "Inter";
  src: url("/fonts/inter-latin-var.woff2") format("woff2");
  font-weight: 100 900;
  font-display: swap;
  unicode-range: U+0000-00FF, U+0131, U+0152-0153, U+2000-206F, U+20AC, U+2122;
}
@font-face {
  font-family: "Inter Fallback";
  src: local("Arial");
  size-adjust: 107.4%;
  ascent-override: 90.2%;
  descent-override: 22.5%;
  line-gap-override: 0%;
}
body { font-family: "Inter", "Inter Fallback", system-ui, sans-serif; }
```
```html
<link rel="preload" href="/fonts/inter-latin-var.woff2" as="font" type="font/woff2" crossorigin>
```
The second block makes Arial take the same space as Inter, so the swap moves nothing. The numbers differ for every font pair. Font tools and several frameworks work them out for you.

## Choose the display rule
| Value | What the visitor sees | Use for |
|---|---|---|
| `swap` | Fallback text at once, the web font when it arrives | Headlines and brand text, with a matched fallback |
| `optional` | The web font only if it is ready almost at once, otherwise the fallback for this page view | Body text, and any site where no shift at all matters most |
| `fallback` | A very short wait, then fallback, then a swap only if the font arrives soon | A middle way |
| `block` | Invisible text for up to three seconds | Icon fonts only. Better to replace those with SVG |

## If the fonts stay on Google Fonts
Add `&display=swap` to the stylesheet address and connect early to the file host.
```html
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
```
Self hosting is still faster, because the stylesheet on another host blocks the first paint.

## Rules that matter
- A font preload needs `crossorigin`, even on your own domain. Without it the font downloads twice.
- Preload only fonts used on the first screen. A preloaded font that is not used steals time from the main image.
- Cache font files for a year under a name that changes when the file changes.
- An icon font for twelve icons is hundreds of KB. Use inline SVG.
- The system font stack costs nothing. For body text it is often the right answer.
- Read the licence before you cut or host a font.

## Output format
1. The font table before. File, weight, size, host, used or not.
2. What was dropped, merged or cut, and the licence note.
3. The `@font-face` rules, the fallback rule and the preload tags.
4. The font table after, with total KB.
5. What you saw on a slow connection. Text visible at once or not, any movement on swap.

## Related skills
`fix-cls` when the swap moves the page. `fix-lcp` when the headline is the main element. `render-blocking-resources` for font stylesheets that block the first paint. `cache-headers` for the font files.

## Limits
Say which pages and widths you checked. Fallback numbers are per font pair, and the ones above fit Inter with Arial only.
