---
name: third-party-scripts
description: Third party script audit that shows what every outside tag costs and cuts the bill. Removes tags nobody uses, loads the rest after the page is usable and moves heavy ones behind a click or off the main thread. Use when analytics, Google Tag Manager, ads, chat widgets, A/B testing, heatmaps, consent banners or social pixels slow a site, PageSpeed Insights says reduce the impact of third party code, or when asked to audit tags, delay or defer third party scripts, or decide which scripts to keep.
metadata:
  version: 1.0.0
---

# Third party scripts

Scripts from other companies are added one at a time, each for a good reason, and never removed. Together they are often the slowest thing on the page. This skill prices each one and gives the owner a keep, delay or remove decision.

**Source.** Built from the tag audits the Rank Arrow team ([rankarrow.com](https://rankarrow.com)) runs for clients. As a marketing agency we add these tags ourselves, so we know which ones earn their place.

## Before you start (restate in four lines)
1. The pages to check and the tag manager in use, if any.
2. Who owns marketing and analytics decisions.
3. The consent rules for the visitors the site serves.
4. What you may change. Tag manager settings, templates, or advice only.

## Step 1. List every outside script
Use the third party section of a Lighthouse report, the network panel grouped by domain and the tag manager container itself.

| Script | Host | Who asked for it | What it does for the business | KB | Main thread ms | Loads when | Decision |
|---|---|---|---|---|---|---|---|

Fill every column. A script with no owner and no purpose is the first to go.

## Step 2. Price each one
Block one host in the browser dev tools, run the lab test three times and compare with the unblocked run. The difference in blocking time, weight and LCP is that script's price. Do this for the five heaviest.

## Step 3. Decide
| Finding | Decision |
|---|---|
| No owner, or the tool was cancelled | Remove |
| Two tools for one job, such as two heatmaps | Keep one |
| A campaign pixel for a campaign that ended | Pause, then remove |
| Needed, but not for the first screen | Delay |
| Used only after a click, such as chat, video or a map | Load on interaction |
| Needed early and heavy | Ask the vendor for a lighter setup, or look for a replacement |

## Step 4. Load each survivor at the right moment
| Tier | What belongs here | How |
|---|---|---|
| Early | The consent manager, kept light | In the head |
| After the page is usable | Analytics and ad pixels | `async` or `defer`, or a tag manager trigger on window loaded instead of page view |
| On interaction | Chat, reviews, video, maps, social embeds | On the first scroll, tap or key press |
| Never | Whatever step 3 removed | |

Load on the first interaction.
```js
let started = false;
function start() {
  if (started) return;
  started = true;
  const s = document.createElement('script');
  s.src = 'https://widget.example.com/chat.js';
  s.async = true;
  document.head.appendChild(s);
}
for (const type of ['pointerdown', 'keydown', 'scroll']) {
  addEventListener(type, start, {once: true, passive: true});
}
```
Other tools that help.
- A connection hint for the two or three hosts that must load early. `<link rel="preconnect" href="https://example-tag-host.com">`.
- Running tags in a web worker, for tags that only collect data. Test each one, since some break.
- Server side tagging, which moves the work off the visitor's phone.

## Tag manager hygiene
- Open the container and count the tags. Pause anything tied to an ended campaign.
- Custom HTML tags are scripts nobody reviews. Read each one.
- A trigger on every page for a tag used on one page is waste.
- An A/B testing snippet that hides the page until it loads delays everything. Shorten its timeout or test on the server.

## Rules that matter
- Removing a tag loses data someone may rely on. It needs the yes of the person who owns it. Pause first, remove later.
- After any delay, prove that conversions and key events still record. Use the debug view of the analytics tool and a real test conversion.
- Fewer scripts before consent is both faster and safer where consent is required.
- Scripts that protect a form from bots load when that form is needed, not on every page.
- Write down what was removed, when and who agreed.

## Output format
1. The inventory table with every column filled.
2. The price of the five heaviest scripts, with the test numbers.
3. The decision for each script and who has to approve it.
4. The exact changes. Tag manager triggers, template edits, code.
5. Proof that tracking still works after the change.
6. Blocking time, INP and weight before and after.

## Related skills
`video-and-embeds` for players and maps. `fix-inp` when tags make taps slow. `speed-regression-check` when a new tag slowed the site. `performance-budget` to cap the number of outside hosts.

## Limits
Say which pages and which consent state you tested. Tags that fire only after consent, on checkout or for logged in visitors are not seen on a first anonymous visit.
