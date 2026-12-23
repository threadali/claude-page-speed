---
name: image-optimization
description: Image optimization that cuts image weight without visible loss. Serves the right size in AVIF or WebP with srcset and sizes, reserves space with width and height, lazy loads what is below the fold and gives the main image priority. Includes a script that lists every image in a folder with size, dimensions and advice. Use when images are slow or heavy, PageSpeed Insights says improve image delivery, properly size images, serve next gen formats or defer offscreen images, or when asked to optimize, compress, resize, convert or lazy load images.
metadata:
  version: 1.0.0
---

# Image optimization

Images are most of the weight on most pages. The fix is rarely a clever tool. It is the right size, the right format and the right loading order, checked file by file.

**Source.** Built from the image rules the Rank Arrow team ([rankarrow.com](https://rankarrow.com)) applies to every site we build. Modern formats, correct sizes, space reserved, and the main image never lazy loaded.

## Before you start (restate in four lines)
1. Where the images live. A folder in the repo, a CMS media library or an image CDN.
2. How pages are built. Templates you can edit, or a page builder.
3. Which image is the main one on each template.
4. What the widest layout is, so you know the largest size worth serving.

## The audit script
```
python scripts/image_audit.py path/to/images
python scripts/image_audit.py public --max-kb 150 --max-width 1920 --json
```
It walks a folder, reads the size and dimensions of every JPEG, PNG, GIF, WebP, AVIF, SVG and BMP from the file header and says what to do with each. Standard library only. It reads files and changes nothing. Real output for the two demo pages in this repo.

```
            KB  size         B/px  type  file and advice
WARN     370.2  640x480      1.23  PNG   slow-page/beans.png
                                         -> over 200 KB; convert to AVIF or WebP; looks like a photo saved as PNG
WARN     215.6  1600x900     0.15  JPEG  slow-page/hero.jpg
                                         -> over 200 KB; convert to AVIF or WebP
OK        12.1  1600x900     0.01  WebP  fixed-page/hero-1600.webp
OK         2.9  800x450      0.01  WebP  fixed-page/hero-800.webp
OK         1.2  400x300      0.01  WebP  fixed-page/beans-400.webp

5 images, 602 KB in total, 586 KB of it in JPEG, PNG, GIF or BMP. 2 need work.
B/px is bytes per pixel. It is a rough guide, so check the result by eye after any change.
```
The demo images are computer made, so they shrink more than a real photo will. Expect a real photo to lose a third to a half of its weight.

## Pick the format
| Image | Use | Starting quality |
|---|---|---|
| Photo | AVIF, with WebP as the fallback | AVIF 50 to 60, WebP 75 to 80 |
| Logo, icon, simple drawing | SVG | Run it through an optimizer |
| Screenshot, chart, flat colour art | WebP lossless or PNG | Lossless |
| Animation | A muted looping video, not a GIF | See `video-and-embeds` |
| Share preview and favicon | JPEG or PNG | Many apps that fetch these do not read newer formats |

Always check the result by eye at full size. Lower the quality until you can see the damage, then go one step back.

## Pick the sizes
Serve an image no wider than the space it fills times two. Make a small set of widths and let the browser choose.

| Slot | Widths to make | Weight to aim for |
|---|---|---|
| Full width hero | 800, 1200, 1600, 2000 | Under 200 KB at the largest |
| Content image | 400, 800, 1200 | Under 100 KB |
| Card or thumbnail | 200, 400 | Under 30 KB |

## The markup
The main image of the page.
```html
<img src="hero-800.avif" srcset="hero-800.avif 800w, hero-1600.avif 1600w" sizes="100vw"
     width="1600" height="900" alt="Fresh roasted coffee beans" fetchpriority="high">
```
Every other image.
```html
<img src="card-400.avif" srcset="card-200.avif 200w, card-400.avif 400w"
     sizes="(min-width: 1024px) 33vw, (min-width: 640px) 50vw, 100vw"
     width="400" height="300" alt="House blend" loading="lazy" decoding="async">
```
With a fallback format.
```html
<picture>
  <source type="image/avif" srcset="hero-800.avif 800w, hero-1600.avif 1600w" sizes="100vw">
  <source type="image/webp" srcset="hero-800.webp 800w, hero-1600.webp 1600w" sizes="100vw">
  <img src="hero-800.jpg" width="1600" height="900" alt="Fresh roasted coffee beans">
</picture>
```
`sizes` must describe the real layout. A card in a three column grid with `sizes="100vw"` downloads an image three times wider than it needs.

## Make the files
With ImageMagick.
```
magick hero.jpg -resize 1600x -quality 55 hero-1600.avif
magick hero.jpg -resize 1600x -quality 78 hero-1600.webp
```
With the sharp library in a Node build script.
```js
import sharp from 'sharp';
for (const w of [800, 1600]) {
  await sharp('hero.jpg').resize({width: w}).avif({quality: 55}).toFile(`hero-${w}.avif`);
  await sharp('hero.jpg').resize({width: w}).webp({quality: 78}).toFile(`hero-${w}.webp`);
}
```
An image CDN does the same on request, from one original, and picks the format the browser accepts. That is the least work on a site with many images or many editors.

## Rules that matter
- Never lazy load the main image. Lazy load everything below the first screen.
- Every image has `width` and `height`, so the page does not jump.
- Keep the originals. Make the web versions from them, never from an earlier web version.
- Do not enlarge a small image to fill a big slot.
- Alt text stays. It serves people using screen readers and it is how search engines read the image.
- Strip camera data, keep the colour profile.
- One hero image. A slider with five heroes loads five heroes.

## Output format
1. The audit table before, with totals.
2. The decision per image or per group. Format, widths, quality.
3. The changed markup for each template.
4. The audit table after, and the weight saved in KB and percent.
5. Images you could not change and why, such as files inside a plugin.

## Related skills
`fix-lcp` when the main image is the slow part. `fix-cls` for jumps caused by images. `video-and-embeds` for video and GIFs. `cache-headers` so images download once.

## Limits
The script reads files on disk. It cannot see how large an image is drawn on the page, so it cannot tell you an image is too big for its slot. Check that in the browser.
