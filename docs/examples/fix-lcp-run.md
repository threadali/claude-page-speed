# A real run of the fix-lcp skill

One request in plain words, sent to Claude Code with this pack installed and nothing else. No site and no files were given. Claude picked the `fix-lcp` skill by itself. The answer below is unedited.

## The request

> LCP on our home page is 4.3 s on mobile. PageSpeed says the LCP element is the hero image, with TTFB 500 ms, load delay 2,100 ms, load time 900 ms and render delay 800 ms. The image is set as a CSS background on a div. How do I fix it?

## The answer

**The browser finds your hero image too late.** Put it in the HTML as a real image with high priority and most of the 2,100 ms load delay goes away. The image weight and the server are not the problem, so don't start with compression or hosting.

| Part | Now | Share | Healthy | Verdict |
|---|---|---|---|---|
| Server response | 500 ms | 12% | under 800 ms | Fine, leave it |
| Load delay | 2,100 ms | 49% | under 10% | The main problem |
| Load time | 900 ms | 21% | about 40% | Fine |
| Render delay | 800 ms | 19% | under 10% | Second problem |

**Why:** the browser scans the HTML for images as soon as it arrives. A CSS background is not in the HTML, so the browser only learns about it after it has downloaded and processed the stylesheets. That wait is your 2.1 s.

## Fix order

1. **Make the image findable (biggest win).** Replace the background with a real image tag, styled with `object-fit: cover` behind the text so it looks the same:

   ```html
   <img src="/img/hero-800.avif"
        srcset="/img/hero-800.avif 800w, /img/hero-1600.avif 1600w"
        sizes="100vw" width="1600" height="900" alt="Describe the picture"
        fetchpriority="high">
   ```

   If it has to stay a background (some page builders force this), add this to the page head instead:

   ```html
   <link rel="preload" as="image" href="/img/hero-800.avif"
         imagesrcset="/img/hero-800.avif 800w, /img/hero-1600.avif 1600w"
         imagesizes="100vw" fetchpriority="high">
   ```

   Also check that no lazy-load plugin or "lazy load background images" setting is catching the hero.

2. **Cut the 800 ms render delay.** Something holds the paint after the image has arrived. The usual causes are stylesheets and scripts in the head, an A/B testing snippet that hides the page, an entrance animation on the hero, or heavy scripts.

3. **Only then look at image weight.** Make sure phones get a phone-sized AVIF or WebP (about 800 px wide), not the desktop file. The real image tag in step 1 handles this.

## What to expect

On paper, step 1 brings LCP to about 2.3 s (500 + about 100 + 900 + 800). That is an estimate, and I can't tell from these four numbers whether you get all of it.

Check First Contentful Paint in the same report:
- **Near 1 s:** the page paints early and only the image was late, so step 1 should recover nearly all of the delay.
- **Near 2.5 s:** the same files that hid the image also block the whole page, so you need step 2 as well to get under 2.5 s.

## Rules and checking

- Give high priority to this one image only.
- Never lazy load it.
- Keep width and height on it, or the layout will jump.
- After the change, run PageSpeed three times: load delay should drop to a few hundred ms and no other part should grow.
- Google's pass or fail uses real visitor data over 28 days, so read that about four weeks after release.

## Open questions

1. **What is the site built on (WordPress with a builder, Shopify, custom)?** It decides whether step 1 is a template edit or a builder setting plus a preload. I assumed you can edit the template.
2. **What is First Contentful Paint in the same report?** It tells us whether step 1 alone passes 2.5 s.
3. **Is 4.3 s the real-visitor number at the top of PageSpeed or the lab run below it?** It changes how you confirm the fix. I assumed the lab run.

## What to notice

- It found the largest of the four parts first and did not start with image compression.
- It gave the fix as markup that can be pasted.
- It said what it assumed and which numbers it still needs.
- It did not promise a result it could not know.
