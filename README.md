# Fast Lane · Claude Web Performance Skills and Agents

Claude Code skills for web performance and Core Web Vitals that find why a site is slow and fix it. You get 24 skills and 6 agents for page speed audits, LCP, INP and CLS fixes, Lighthouse and PageSpeed Insights reports, image optimization, caching and CDN setup, JavaScript bundle size, third party scripts, WordPress, Shopify and Next.js speed, and performance budgets. Install once and ask in plain words.

[![License MIT](https://img.shields.io/badge/license-MIT-blue.svg)](LICENSE)
[![Claude Code plugin](https://img.shields.io/badge/Claude%20Code-plugin-orange.svg)](#install-in-60-seconds)
[![Skills 24](https://img.shields.io/badge/skills-24-brightgreen.svg)](#the-24-web-performance-skills)
[![Agents 6](https://img.shields.io/badge/agents-6-brightgreen.svg)](#the-web-performance-agent-team)

**Who it is for.** Developers, freelancers, SEO people and agencies who get handed a red PageSpeed report and have to turn it green, and site owners who want to know which two fixes matter out of the thirty a tool lists.

**What you get.**

- A page speed audit that reads real visitor data first and returns a ranked fix list, not a wall of warnings
- A pass or fail answer on Core Web Vitals per template and device, with the cause of each failing number
- A fix for a slow LCP that finds which of its four parts is slow before touching the image
- A fix for a slow INP that names the tap, the script behind it and the part that costs most
- A fix for layout shift that records every jump, also the ones after the page has loaded
- Lighter images, fonts, video and embeds, and the markup that loads them in the right order
- Cache headers, compression and a CDN set up so nothing is downloaded twice
- A price for every third party tag, and a keep, delay or remove decision the owner can sign off
- The order of work for WordPress, Shopify and Next.js, where the platform decides what is possible
- A performance budget in your pipeline, so the site stays fast after you fixed it
- Six small Python scripts with nothing to install, and nothing deployed, purged or removed without your yes

## Install in 60 seconds

In Claude Code run

```
/plugin marketplace add threadali/fast-lane-performance-claude-skills
/plugin install fast-lane-performance@fast-lane-performance
```

Then just ask. "Why is my site slow on phones", "Fix the LCP on my product page" or "Do we pass Core Web Vitals". Claude picks the right web performance skill by itself. You can also call one by name, for example `/fast-lane-performance:page-speed-audit`.

Already use the [Rank Arrow marketplace](https://github.com/threadali/rankarrow-claude-skills)? Then one line is enough.

```
/plugin install fast-lane-performance@rankarrow
```

Prefer plain files? Copy the skills and agents into your Claude folder instead. This works in macOS, Linux and Git Bash on Windows.

```
git clone https://github.com/threadali/fast-lane-performance-claude-skills
mkdir -p ~/.claude/skills ~/.claude/agents
cp -r fast-lane-performance-claude-skills/skills/* ~/.claude/skills/
cp fast-lane-performance-claude-skills/agents/*.md ~/.claude/agents/
```

<details>
<summary>Update or remove</summary>

```
/plugin marketplace update fast-lane-performance
/plugin uninstall fast-lane-performance@fast-lane-performance
```

</details>

## The 24 web performance skills

The skills follow one loop. Measure, find the slow part, fix it, then guard it.

```mermaid
flowchart LR
  A[Measure] --> B[Find the slow part]
  B --> C[Fix]
  C --> D[Guard]
  D --> A
```

### Page speed audit and Core Web Vitals measurement skills

| Skill | Ask it to |
|---|---|
| `page-speed-audit` | Find why a page is slow and rank the fixes, with a script that checks a live page |
| `core-web-vitals-report` | Say whether a site passes LCP, INP and CLS with real visitor data, and which pages fail |
| `lighthouse-report` | Turn a Lighthouse or PageSpeed Insights report into a short fix list |
| `real-user-monitoring` | Measure Core Web Vitals from your own visitors and name the slow element |
| `speed-regression-check` | Find what made a site slower after a release, a plugin update or a new tag |

### LCP, INP, CLS and TTFB fix skills

| Skill | Ask it to |
|---|---|
| `fix-lcp` | Make the main content show sooner by fixing the slowest of the four parts of LCP |
| `fix-inp` | Make the page answer taps and clicks quickly by finding the slow interaction |
| `fix-cls` | Stop the page from jumping, during load and after |
| `server-response-time` | Cut the time to first byte with page caching, faster queries and less work per request |

### Image optimization, web font and video skills

| Skill | Ask it to |
|---|---|
| `image-optimization` | Serve the right size in AVIF or WebP with lazy loading, with a script that audits a folder |
| `web-font-loading` | Load fonts with no invisible text, no jump on swap and fewer files |
| `video-and-embeds` | Replace heavy video players, maps and social embeds with click to load placeholders |

### JavaScript, CSS and third party script skills

| Skill | Ask it to |
|---|---|
| `javascript-bundle-size` | Shrink the bundle with code splitting, on demand loading and lighter libraries |
| `render-blocking-resources` | Clear blocking stylesheets and scripts, with critical CSS where it pays |
| `third-party-scripts` | Price every analytics tag, pixel and widget and decide what to keep, delay or remove |
| `smooth-animations` | Fix janky animation and scrolling |

### Caching, CDN and instant navigation skills

| Skill | Ask it to |
|---|---|
| `cache-headers` | Give every file the right cache lifetime, with a script that checks a live page |
| `cdn-and-compression` | Set up a CDN, edge caching, Brotli and HTTP/3 |
| `instant-navigation` | Make the next page and the back button instant with speculation rules and the back and forward cache |

### WordPress, Shopify and Next.js speed skills

| Skill | Ask it to |
|---|---|
| `wordpress-speed` | Speed up WordPress and WooCommerce in the order that pays most |
| `shopify-speed` | Speed up a Shopify store by trimming apps, theme code and media |
| `nextjs-react-performance` | Make a Next.js or React app load and respond faster |

### Performance budget and reporting skills

| Skill | Ask it to |
|---|---|
| `performance-budget` | Set speed limits and fail the build when a change breaks them |
| `speed-report` | Write a one page speed report a client or a manager can act on |

## The web performance agent team

Six Claude Code subagents that work like a small performance practice. Talk to the lead. It measures, hands each part to a specialist, checks what comes back and gives you one answer. More in [docs/agent-team.md](docs/agent-team.md).

| Agent | Talk to it when |
|---|---|
| `performance-lead` | You want a site made faster and one plan or one finished fix back |
| `core-web-vitals-auditor` | You want numbers and causes before anyone changes anything. It cannot edit files |
| `image-media-optimizer` | Images, fonts, video or embeds are heavy or load in the wrong order |
| `caching-cdn-engineer` | The server is slow, or caching, compression or a CDN needs setting up |
| `javascript-css-trimmer` | There is too much script or CSS, taps are slow or the page jumps |
| `platform-speed-specialist` | The slow part lives in WordPress, Shopify, Next.js or React |

## A worked example

This repo ships a made up page with the speed mistakes we meet most often. One command checks it. The output below is real and unedited.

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
```

The same page after the fixes from `render-blocking-resources`, `fix-lcp`, `image-optimization`, `video-and-embeds` and `third-party-scripts`.

```
10 pass, 0 warn, 0 fail, 3 skipped
```

Page weight went from 589 KB to 7.5 KB, and the blocking scripts from seven to none. The demo images are computer made, so they shrink more than real photos will. Every change, both pages and the full output are in [docs/examples/slow-page-before-and-after.md](docs/examples/slow-page-before-and-after.md). Run the script on a live address and it also checks the server response, compression and cache headers.

For an answer from a skill itself, see [docs/examples/fix-lcp-run.md](docs/examples/fix-lcp-run.md). One request in plain words about a hero image set as a CSS background, and the unedited reply with the cause, the markup to paste and the questions still open.

## How it behaves

Every skill restates your brief, measures before it changes anything and says for each number whether it comes from real visitors or a lab test. Real visitor data decides pass or fail. It makes one change at a time and measures after each. Deploying, purging a cache, changing server settings and removing a tag, a plugin or an app all wait for your yes. It never promises a ranking gain, and it marks anything it could not check as not checked.

## FAQ

### What are Claude Code skills?

A skill is a folder with a `SKILL.md` file that teaches Claude one job, such as fixing a slow LCP. Claude reads the short description of every installed skill and loads the full method only when your request matches it. That keeps the context small and the method the same every time.

### Can Claude Code fix Core Web Vitals?

Yes. Give it the page and the numbers, or let it read them. The `core-web-vitals-report` skill says which of LCP, INP and CLS fails for real visitors, and `fix-lcp`, `fix-inp` and `fix-cls` find the cause and change the code. The result shows in a lab test at once and in Google's real visitor data after about four weeks.

### How do I improve my PageSpeed Insights or Lighthouse score?

Save the report as JSON and ask for the `lighthouse-report` skill. Its script shows which metric loses the most points and lists the fixes by the time each one saves. Start with the top one. A higher score follows from faster metrics, so the skill works on the metrics and not on the score.

### What is a good LCP, INP and CLS?

LCP of 2.5 seconds or less, INP of 200 milliseconds or less and CLS of 0.1 or less. Google looks at the 75th percentile of real visits over the last 28 days, with phones and desktops judged apart. A page passes when all three are good.

### Why is my lab score good while Core Web Vitals fail?

A lab test loads the page once on one simulated phone and never taps anything. Real visitors use slower phones, scroll, tap and stay longer. So INP only exists in real data, and layout shift is often worse there. The `core-web-vitals-report` skill explains the gap for your pages.

### Does it work with WordPress, Shopify and Next.js?

Yes. There is a skill for each. `wordpress-speed` covers hosting, page cache, plugins and the database. `shopify-speed` covers apps, theme code and media. `nextjs-react-performance` covers rendering, client script, data fetching and redraws. The other skills work on any site.

### Does it run Lighthouse for me?

Claude can run the Lighthouse command line tool when Node is on your machine, and the skill reads the report. The six scripts in this pack need only Python 3. They check a live page, cache headers, an image folder, a build folder against a budget, a Lighthouse report and a set of Core Web Vitals numbers.

### Do I need an API key?

No. The scripts work without one. A free Chrome UX Report API key is useful if you want real visitor data for many pages at once, and the skill tells you where to keep it so it is never written to a file.

### Will it change my live site by itself?

No. It measures, proposes and edits files in your project. Deploying, changing server or CDN settings, purging a cache and removing tags, plugins or apps each stop for your yes, and a removal comes with a way back where the system allows.

### Does it work outside Claude Code?

The skills are plain Markdown in the open Agent Skills format, so other tools that read `SKILL.md` folders can use them. The plugin commands and the agents need Claude Code.

### Is it free?

Yes. Everything here is under the MIT licence. You only need your own Claude plan.

## More Claude skills from Rank Arrow

All sets install the same way and work together. The hub that lists them all is [Rank Arrow · Claude Skills](https://github.com/threadali/rankarrow-claude-skills).

| Skill set | What it helps with |
|---|---|
| [Ship It](https://github.com/threadali/ship-it-webdev-claude-skills) | Web development from idea to live |
| [Pixel Perfect](https://github.com/threadali/pixel-perfect-design-claude-skills) | Design |
| [Locked Down](https://github.com/threadali/locked-down-security-claude-skills) | Security |
| [Page One](https://github.com/threadali/page-one-seo-claude-skills) | SEO audits, keyword research, topical maps and content briefs |
| [Answerable](https://github.com/threadali/answerable-aeo-claude-skills) | Getting cited by ChatGPT, Perplexity and Google AI Overviews |
| [SEO Agency Autopilot](https://github.com/threadali/seo-agency-autopilot-claude-skills) | Running an SEO agency day to day |
| [Converted](https://github.com/threadali/converted-cro-claude-skills) | Conversion rate optimisation |
| [Measured](https://github.com/threadali/measured-analytics-claude-skills) | Analytics and tracking |
| [Human Touch](https://github.com/threadali/human-touch-copywriting-claude-skills) | Copywriting that reads like a person |
| [Click Magnet](https://github.com/threadali/click-magnet-ads-claude-skills) | Paid ads |
| [Feed Worthy](https://github.com/threadali/feed-worthy-social-claude-skills) | Social media content |
| [Inbox Ready](https://github.com/threadali/inbox-ready-email-claude-skills) | Email marketing |
| [Press Worthy](https://github.com/threadali/press-worthy-pr-claude-skills) | Digital PR and earned coverage |
| [Pipeline Full](https://github.com/threadali/pipeline-full-sales-claude-skills) | Sales |
| [Scroll Stopper](https://github.com/threadali/scroll-stopper-video-claude-skills) | Short video |

## Why I built this

I run an SEO agency. Every month a client sends me a red PageSpeed report and asks what to do. The honest answer is almost never thirty fixes. It is two or three, in the right order, measured before and after with real visitor numbers. I wanted Claude to work the way my team does, so it finds the cause first and does not hand back a list of everything a tool can flag.

## Contributing

Ideas and fixes are welcome as issues or pull requests. Please follow the [Contributor Covenant](https://www.contributor-covenant.org/). Report security problems privately through GitHub security advisories. To check the repo before a pull request run `python scripts/validate.py`.

## Credits

Made by Ali Sheikh. [Rank Arrow](https://rankarrow.com) · [LinkedIn](https://www.linkedin.com/in/thread-ali/) · [YouTube](https://www.youtube.com/@AliSheikhSEO) · [Facebook](https://www.facebook.com/AliSheikhSEO/)

**License** [MIT](LICENSE)
