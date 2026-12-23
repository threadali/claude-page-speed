# A slow page, before and after

This folder holds a made up page for a coffee roaster that carries the speed mistakes we meet most often, and the same page after the fixes. Nothing here is a real business. Every block below is the real output of a script in this repo, copied without edits. You can run each command yourself from the repo root.

## The slow page

[slow-page/index.html](slow-page/index.html) loads four stylesheets and seven scripts in the head, six of them from other hosts. The main image is lazy loaded and has no size. A video player and a map load with the page.

```
python skills/page-speed-audit/scripts/page_check.py docs/examples/slow-page/index.html
```
```
Page check (local file): docs/examples/slow-page/index.html

SKIP  Server           Needs a live address. A local file has no server response to measure
SKIP  Transfer         Needs a live address. A local file has no server response to measure
PASS  Document         HTML is 2.4 KB uncompressed
PASS  Document         54 elements
FAIL  Render blocking  7 script(s) in the head block rendering. Add defer or move them. First: https://code.jquery.com/jquery-3.7.1.min.js
WARN  Render blocking  4 stylesheets block rendering. Merge them, inline the critical part or load the rest late
FAIL  Render blocking  8 blocking file(s) come from another host, so first paint waits on a second connection. First: https://fonts.googleapis.com/css2?family=Inter:wght@400;6...
FAIL  Images           5 of 5 images have no width and height, so the page jumps as they load. First: hero.jpg
FAIL  Images           The first large image is lazy loaded (hero.jpg). If it is the main image this delays LCP. Load it eagerly
WARN  Images           2 image(s) after the third load eagerly. Add loading=lazy to the ones below the fold
WARN  Images           5 of 5 images have no srcset, so phones download the desktop size
WARN  Images           5 image(s) are JPEG, PNG or GIF by file name with no AVIF or WebP source
WARN  Fonts            Google Fonts is loaded without display=swap, so text can stay invisible while the font loads
WARN  Fonts            Fonts come from Google Fonts. Self hosting them removes two connections from the first paint
WARN  Embeds           2 video, map or social embed(s). Show an image with a play button and load the real embed on click
WARN  Embeds           2 iframe(s) without loading=lazy
WARN  Third party      Scripts load from 6 other hosts (cdn.jsdelivr.net, code.jquery.com, connect.facebook.net, static.heatmap-vendor.example, widget.chat-vendor.example, www.googletagmanager.com). Check each one still earns its place
SKIP  Caching          Needs a live address. Cache headers come from the server
PASS  Weight           0.2 KB of JavaScript in 7 file(s) (local files, text measured after gzip, 5 of 13 files found on disk)
WARN  Weight           The largest image is 370 KB (beans.png). Aim for under 200 KB
PASS  Weight           589 KB in the files checked

4 pass, 10 warn, 4 fail, 3 skipped
Fix first:
  1. [Render blocking] 7 script(s) in the head block rendering
  2. [Render blocking] 8 blocking file(s) come from another host, so first paint waits on a second connection
  3. [Images] 5 of 5 images have no width and height, so the page jumps as they load
Lab check from one machine. Confirm with field data before and after a fix.
```

## What was changed

| Finding | Change |
|---|---|
| 7 blocking scripts in the head | One small script with `defer`. The library it needed was dropped, because the page used it for ten lines of work |
| 4 blocking stylesheets, two from other hosts | One stylesheet. The unused slider styles and the icon font were removed |
| Fonts from another host with no display rule | The system font stack. A hosted WOFF2 file with a display rule is the other good answer |
| Main image lazy loaded, no size, one large JPEG | A real image tag with width, height, two WebP sizes, high priority and a preload |
| Product photos as PNG with no size | WebP at the size they are shown, with width, height and lazy loading |
| A video player and a map in the page | A button with a poster that loads the player on click, and the address as text with a link to the map |
| Scripts from 6 other hosts | One, loaded with `async` |

## The fixed page

[fixed-page/index.html](fixed-page/index.html)

```
python skills/page-speed-audit/scripts/page_check.py docs/examples/fixed-page/index.html
```
```
Page check (local file): docs/examples/fixed-page/index.html

SKIP  Server           Needs a live address. A local file has no server response to measure
SKIP  Transfer         Needs a live address. A local file has no server response to measure
PASS  Document         HTML is 2.5 KB uncompressed
PASS  Document         50 elements
PASS  Render blocking  No blocking script in the head
PASS  Render blocking  1 render blocking stylesheet(s)
PASS  Images           Every image reserves its space with width and height
PASS  Images           The first large image is loaded with high priority
INFO  Fonts            No web font found in the HTML. Fonts declared in external CSS are not seen by this check
PASS  Embeds           No iframe or video in the HTML
PASS  Third party      Scripts load from 1 other host(s) (www.googletagmanager.com)
SKIP  Caching          Needs a live address. Cache headers come from the server
PASS  Weight           0.4 KB of JavaScript in 2 file(s) (local files, text measured after gzip, 4 of 5 files found on disk)
PASS  Weight           7.5 KB in the files checked

10 pass, 0 warn, 0 fail, 3 skipped
Lab check from one machine. Confirm with field data before and after a fix.
```

## The images

```
python skills/image-optimization/scripts/image_audit.py docs/examples
```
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
The demo images are computer made, so they shrink far more than a real photo will. Expect a real photo to lose a third to a half of its weight.

## The weight

```
python skills/performance-budget/scripts/budget_check.py docs/examples/slow-page
```
```
      measure                now KB  budget KB  detail
      js_kb                     0.2             1 files
      largest_js_kb             0.2             app.js
      css_kb                    0.7             2 files
      largest_css_kb            0.4             styles.css
      html_kb                   1.1             1 files
      image_kb                585.8             2 files
      largest_image_kb        370.2             beans.png
      font_kb                   0.0             0 files
      total_kb                587.8             

No budget given. Run with --init to write one, then pass it with --budget.
```
```
python skills/performance-budget/scripts/budget_check.py docs/examples/fixed-page
```
```
      measure                now KB  budget KB  detail
      js_kb                     0.4             1 files
      largest_js_kb             0.4             app.js
      css_kb                    0.6             1 files
      largest_css_kb            0.6             styles.css
      html_kb                   1.1             1 files
      image_kb                 16.1             3 files
      largest_image_kb         12.1             hero-1600.webp
      font_kb                   0.0             0 files
      total_kb                 18.2             

No budget given. Run with --init to write one, then pass it with --budget.
```

## What this example does not show

A local file has no server, so the checks for server response, compression and cache headers are skipped. Run the same script on a live address to get those. The script is a lab check from one machine. It does not replace real visitor data.
