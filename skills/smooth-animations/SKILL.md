---
name: smooth-animations
description: Smooth animation and scrolling without dropped frames. Finds what causes jank, moves motion to transform and opacity, removes forced layout and keeps heavy work off the main thread while things move. Use when an animation, a transition, a carousel, a sticky header or scrolling is janky, choppy or stutters, frames drop on phones, Lighthouse says avoid non composited animations, or when asked whether to animate with CSS or JavaScript, when to use will-change, or how to reach 60 frames per second.
metadata:
  version: 1.0.0
---

# Smooth animations

Motion feels smooth when every frame is ready in time. At 60 frames per second that is under 17 ms per frame, and the browser needs part of it. This skill finds what makes frames late and moves the work where it is cheap.

**Source.** Built from the motion rules the Rank Arrow team ([rankarrow.com](https://rankarrow.com)) follows in the interfaces we build. Animate what the browser can move without redrawing the page.

## Before you start (restate in four lines)
1. What stutters. A named animation, scrolling, a drag.
2. When. Always, only during load, or only on phones.
3. How it is built. CSS, a script library, a framework's state.
4. The devices that matter.

## Step 1. See the dropped frames
Open Chrome DevTools, Performance, slow the CPU four times and record the motion. Read the Frames track for dropped frames and the main track for what filled them. In the Rendering tab, switch on paint flashing and the frame rate meter. Then try a real mid range phone, because that is where it shows.

## Step 2. Know what each property costs
| You animate | The browser must | Cost |
|---|---|---|
| `transform`, `opacity` | Move or fade a layer it already drew | Low. Can run apart from the main thread |
| `color`, `background-color`, `box-shadow`, `border-radius` | Repaint the element | Medium |
| `width`, `height`, `top`, `left`, `margin`, `padding`, `font-size` | Lay out the page again, then repaint | High, every frame |

| Instead of | Use |
|---|---|
| `top` and `left` | `transform: translate()` |
| `width` and `height` | `transform: scale()`, or grow a grid row from `0fr` to `1fr` |
| An animated `box-shadow` | A layer with the shadow whose `opacity` changes |
| A height change to show and hide | Measure once, then animate `transform` |

## Step 3. Match the symptom
| Symptom | Cause | Fix |
|---|---|---|
| Stutters only while the page loads | The main thread is busy with scripts | Use CSS or the Web Animations API with `transform` and `opacity`, which keep running. Start the motion after load |
| Stutters always, worse on phones | A layout or paint property is animated | Use the table above |
| Scrolling stutters | A scroll listener that reads layout, a fixed background, large blur or shadow | An intersection observer, no fixed backgrounds, lighter effects |
| A hitch on the first frame | A layer or an image is prepared at the last moment | Add `will-change` just before the motion and remove it after |
| A script animation is uneven | It runs on a timer | Use `requestAnimationFrame` or the Web Animations API |
| A framework animation is slow | Every frame goes through state and a redraw | Change a style or a CSS variable through a ref |

## Forced layout
Reading a size right after changing a style makes the browser lay out the page at once. In a loop that is layout on every pass.
```js
// slow, read and write take turns
for (const el of items) el.style.height = el.offsetWidth * 0.5 + 'px';

// fast, read everything, then write everything
const widths = items.map((el) => el.offsetWidth);
items.forEach((el, i) => { el.style.height = widths[i] * 0.5 + 'px'; });
```
The usual readers are `offsetWidth`, `offsetHeight`, `getBoundingClientRect()`, `scrollTop` and `getComputedStyle()`.

## Motion that runs apart from the main thread
```js
card.animate(
  [{transform: 'translateY(16px)', opacity: 0}, {transform: 'none', opacity: 1}],
  {duration: 240, easing: 'ease-out', fill: 'both'}
);
```
```css
@media (prefers-reduced-motion: reduce) {
  *, *::before, *::after { animation-duration: 0.01ms !important; transition-duration: 0.01ms !important; }
}
```

## Rules that matter
- `will-change` goes on the element that is about to move and comes off afterwards. On everything, it eats memory and makes things slower.
- Scroll and touch listeners are passive unless they must cancel the scroll.
- Respect the reduced motion setting.
- Motion that changes layout also adds to layout shift. Smooth is not enough if things around it move.
- Test with the CPU slowed. Every animation is smooth on a new laptop.

## Output format
1. What animates. Element, property, how it is driven.
2. Frame times before, with the device and the slowdown.
3. The cause of each late frame.
4. The change, with the code.
5. Frame times after.
6. What was checked on a real phone and what was not.

## Related skills
`fix-inp` when the page is slow to answer a tap. `fix-cls` when motion moves the layout. `nextjs-react-performance` for animations driven by state. `instant-navigation` for transitions between pages.

## Limits
Say which device and slowdown you tested with. Frame timings from a fast machine do not predict a phone.
