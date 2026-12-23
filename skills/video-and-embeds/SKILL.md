---
name: video-and-embeds
description: Lazy loading for videos and embeds so a YouTube or Vimeo player, a Google Map, a social post or a background video stops slowing the first load. Shows a light placeholder and loads the real thing on click or when the visitor scrolls near it. Use when a video embed, a map, an Instagram or X post, a hero video or an iframe makes a page slow, PageSpeed Insights says lazy load third party resources with facades, or when asked to lazy load a video, an iframe or a map, or to replace a GIF with video.
metadata:
  version: 1.0.0
---

# Video and embeds

One video embed can pull in more script than the rest of the page, before anyone presses play. This skill keeps the video and the map, and makes the visitor pay for them only when they want them.

**Source.** Built from the embed patterns the Rank Arrow team ([rankarrow.com](https://rankarrow.com)) uses on client sites, where a video on the home page is often the single heaviest thing on it.

## Before you start (restate in four lines)
1. Every embed on the page and where it sits. First screen or below.
2. Which ones visitors really use. Check the play rate if you have it.
3. Whether the embed sets cookies before consent.
4. What you may change. The template, the CMS block, the plugin.

## Pick the pattern
| Embed | Pattern | Why |
|---|---|---|
| Video player from a video site | Click to load. A poster image with a play button | Nothing from the video host loads until the click |
| Any iframe below the first screen | `loading="lazy"` with width and height | One attribute, no script |
| Map | A static image or the address as text with a link, the live map on click | Most visitors only need the address |
| Social post | A plain quote with a link, or load when scrolled near | The embed script is heavy and tracks visitors |
| Your own video file | A `video` tag that loads nothing until play | Full control |
| Background or hero video | A poster first, a short muted loop, skipped on phones and slow connections | The poster is the main element, not the video |
| Animated GIF | A muted looping video | A fraction of the weight |

## Click to load
```html
<button class="facade" type="button" data-embed="https://www.youtube-nocookie.com/embed/VIDEO_ID?autoplay=1"
        aria-label="Play the video How we roast">
  <img src="poster-800.webp" width="800" height="450" alt="" loading="lazy" decoding="async">
  <span class="play">Play</span>
</button>
```
```js
document.querySelectorAll('.facade').forEach((button) => {
  button.addEventListener('click', () => {
    const frame = document.createElement('iframe');
    frame.src = button.dataset.embed;
    frame.title = button.getAttribute('aria-label');
    frame.allow = 'autoplay; encrypted-media';
    frame.allowFullscreen = true;
    button.replaceWith(frame);
  });
});
```
```css
.facade, .facade + iframe, iframe.video { display: block; width: 100%; max-width: 800px; aspect-ratio: 16 / 9; border: 0; padding: 0; }
```
The address carries `autoplay=1`, so the first click plays. Host the poster yourself at the size you show it.

## Load when scrolled near
```html
<iframe data-src="https://www.google.com/maps/embed?pb=..." width="600" height="450" title="Map of the shop"></iframe>
```
```js
const io = new IntersectionObserver((entries) => {
  for (const e of entries) {
    if (!e.isIntersecting) continue;
    e.target.src = e.target.dataset.src;
    io.unobserve(e.target);
  }
}, {rootMargin: '400px'});
document.querySelectorAll('iframe[data-src]').forEach((f) => io.observe(f));
```
For a plain iframe, `loading="lazy"` does the same with no script.

## Your own video
```html
<video controls preload="none" poster="poster.webp" width="1280" height="720" playsinline>
  <source src="clip.webm" type="video/webm">
  <source src="clip.mp4" type="video/mp4">
</video>
```
Make the files small before you publish them.
```
ffmpeg -i in.mov -vf "scale=-2:720" -c:v libx264 -crf 26 -preset slow -c:a aac -b:a 128k -movflags +faststart clip.mp4
ffmpeg -i in.mov -vf "scale=-2:720" -c:v libvpx-vp9 -crf 34 -b:v 0 -c:a libopus -b:a 96k clip.webm
ffmpeg -i anim.gif -movflags +faststart -pix_fmt yuv420p -vf "scale=trunc(iw/2)*2:trunc(ih/2)*2" anim.mp4
```
A looping background clip uses `autoplay muted loop playsinline`, has no sound track and stays under about 2 MB. For that clip only, put `-an` in place of the two audio settings to remove the sound. Leave the clip out when the visitor asked for reduced motion or data saving.

## Rules that matter
- The placeholder has the exact size of the embed. Otherwise the page jumps on load.
- The placeholder is a real button with a label, so keyboards and screen readers can use it.
- Only muted video may start by itself.
- Never lazy load the poster of a video that is the main element of the first screen.
- Keep the video title, the transcript and the video structured data on the page. Search engines read those, not the player.
- A click to load pattern is also a clean consent gate. Nothing from the other company loads before the click.

## Output format
1. The embed table. What, where on the page, weight and requests before, pattern chosen.
2. The changed markup, script and CSS.
3. Weight and requests after, and the main element timing if it changed.
4. What you tested. First click plays, keyboard works, no jump, phone and desktop.
5. Embeds left as they are and why.

## Related skills
`third-party-scripts` for chat widgets and tags. `image-optimization` for the poster. `fix-cls` for jumps around embeds. `fix-lcp` when a video poster is the main element.

## Limits
Say which embeds you measured and how. The weight of an embed changes when its provider changes it, so measure today.
