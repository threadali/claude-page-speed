---
name: page-speed-audit
description: Page speed audit that finds why a website or page is slow and returns a ranked fix list. Reads real visitor data first, a Lighthouse lab run second, then runs a script that checks server response, compression, caching, render blocking files, images, fonts, embeds and third party scripts. Use when asked for a page speed audit, a website speed test, a web performance audit, why a site or page loads slowly, how to speed up a website, or what to fix first to make a site faster.
metadata:
  version: 1.0.0
---

# Page speed audit

A slow page has one or two causes that matter and twenty that do not. This skill finds the ones that matter, proves them with numbers and puts the fixes in the order that pays most.

**Source.** Built from the page speed work the Rank Arrow team ([rankarrow.com](https://rankarrow.com)) does on client sites. We are an SEO agency, so we care about what real visitors and Google see, not about a perfect lab score.

## Before you start (restate in four lines)
1. The site and the pages that matter. Pick one page per template, such as home, category, product or article, and landing page.
2. Who visits. Mostly phones or desktops, and from which countries.
3. The platform. WordPress, Shopify, Next.js, a custom app or static files.
4. What you may change. Code, server settings, the tag manager, or advice only.

## The method
1. **Real visitors first.** Use `core-web-vitals-report` to see whether each template passes LCP, INP and CLS at the 75th percentile on phones. If a page passes all three with real visitors, say so plainly. The rest is polish.
2. **Lab run second.** Run Lighthouse on a phone profile three times per template and keep the middle run. Use `lighthouse-report` to read it. The lab explains why. It does not decide pass or fail.
3. **Run the page check script** on each template. It catches the plain mistakes in seconds.
4. **Name the slow phase.** Use the table below. Most pages lose most of their time in one phase.
5. **Rank the fixes.** Score each one by the metric it moves, the time or weight it saves, the share of visits on that template and the effort.
6. **Fix one thing at a time** and measure after each. Lab numbers move at once. Real visitor numbers take 28 days to fully show a change.

## The page check script
```
python scripts/page_check.py https://example.com/
python scripts/page_check.py path/to/saved-page.html
python scripts/page_check.py https://example.com/ --json
```
It reads one page and the headers of the files it loads and prints PASS, WARN or FAIL for the server response, redirects, compression, HTML size, element count, blocking scripts and stylesheets, image sizes and priority, lazy loading, fonts, embeds, third party hosts, cache lifetimes and total weight. Standard library only. It sends plain GET and HEAD requests and changes nothing. A local file skips the checks that need a server.

Real output for a demo page that carries the usual mistakes, shortened to six of its lines and the count.

```
FAIL  Render blocking  7 script(s) in the head block rendering. Add defer or move them. First: https://code.jquery.com/jquery-3.7.1.min.js
FAIL  Render blocking  8 blocking file(s) come from another host, so first paint waits on a second connection. First: https://fonts.googleapis.com/css2?family=Inter:wght@400;6...
FAIL  Images           5 of 5 images have no width and height, so the page jumps as they load. First: hero.jpg
FAIL  Images           The first large image is lazy loaded (hero.jpg). If it is the main image this delays LCP. Load it eagerly
WARN  Embeds           2 video, map or social embed(s). Show an image with a play button and load the real embed on click
WARN  Weight           The largest image is 370 KB (beans.png). Aim for under 200 KB

4 pass, 10 warn, 4 fail, 3 skipped
```

The first byte time includes DNS and the secure connection, and it is measured from the machine that runs the script. On a busy machine or a slow line it reads high. Run it twice before you trust a bad number.

## Find the slow phase
| Phase | Sign | Go to |
|---|---|---|
| Server | First byte after 800 ms | `server-response-time`, `cdn-and-compression` |
| First paint | Long white screen after the first byte, blocking files in the head | `render-blocking-resources`, `web-font-loading` |
| Main content | Main image or headline shows late, LCP over 2.5 s | `fix-lcp`, `image-optimization` |
| Response to taps | INP over 200 ms, or lab blocking time over 200 ms | `fix-inp`, `javascript-bundle-size`, `third-party-scripts` |
| Stability | Content jumps, CLS over 0.1 | `fix-cls` |
| Second view | Files download again on every visit | `cache-headers`, `instant-navigation` |
| Platform | The cause sits in the platform | `wordpress-speed`, `shopify-speed`, `nextjs-react-performance` |

## Rank the fixes
| Question | Scores high when |
|---|---|
| Which metric does it move | A failing Core Web Vital, not a passing one |
| How much | Hundreds of milliseconds or hundreds of KB, not tens |
| How many visits | The template carries a large share of traffic or revenue |
| How hard | A setting or one template, not a rebuild |

Put settings and template fixes first. A rebuild goes last even when it would win the most, unless nothing else can make the page pass.

## Rules that matter
- Real visitor data beats lab data. A lab score of 95 on a page that fails with real visitors is still a failing page.
- Test as a phone on a slow connection. Most sites are judged on that.
- Do not chase 100. Past the pass line, time is better spent elsewhere.
- One change at a time, or you will not know what worked.
- Never promise a ranking gain. Speed helps visitors and helps a little in search when pages are otherwise close.
- Nothing is deployed, purged or removed without the person's yes.

## Output format
1. Verdict in one line. Passes, fails or cannot tell, per template, on phones.
2. Real visitor numbers. LCP, INP and CLS at the 75th percentile, with the source and the dates.
3. The slow phase for each template and the evidence.
4. The ranked fix table with fix, metric it moves, expected gain, effort and who does it.
5. The script output for each address checked.
6. What was not checked and why.
7. The date to measure again.

## Related skills
`core-web-vitals-report` for the real visitor numbers. `lighthouse-report` for the lab run. `speed-report` to turn the audit into one page a client can read. `performance-budget` to keep the gains.

## Limits
Say which pages and which device you tested, whether the numbers come from real visitors or a lab, and that a script cannot see images set in CSS, content added by JavaScript or anything behind a login.
