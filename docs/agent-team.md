# The agent team

A team of Claude Code agents that work like a small web performance practice. You talk to the performance lead. The lead measures, hands each part to the right specialist, checks what comes back and gives you one result. Nothing is deployed, purged or removed without your approval.

| Agent | Does | Skills it uses |
|---|---|---|
| `performance-lead` | Measures, plans, hands off, checks and reports back | page-speed-audit, speed-report, performance-budget, speed-regression-check, and the rest through the team |
| `core-web-vitals-auditor` | Reads real visitor data and lab runs and names the cause of each failing metric. Read only | core-web-vitals-report, lighthouse-report, real-user-monitoring, fix-lcp, fix-inp, fix-cls |
| `image-media-optimizer` | Makes images, fonts, video and embeds light and well ordered | image-optimization, fix-lcp, web-font-loading, video-and-embeds |
| `caching-cdn-engineer` | Makes the server answer fast and nothing download twice | server-response-time, cache-headers, cdn-and-compression, instant-navigation |
| `javascript-css-trimmer` | Cuts script and CSS, fixes slow taps, layout shift and janky motion | render-blocking-resources, javascript-bundle-size, third-party-scripts, fix-inp, fix-cls, smooth-animations |
| `platform-speed-specialist` | Fixes what lives in WordPress, Shopify, Next.js or React | wordpress-speed, shopify-speed, nextjs-react-performance |

## How a job flows
1. You ask the lead, for example "our product pages fail Core Web Vitals on phones".
2. The lead restates the brief in five lines and runs the audit.
3. The auditor reads real visitor data and a lab run and names the cause of each failing metric.
4. The lead hands each cause to its specialist, one area each, and they work at the same time on separate files.
5. Each specialist measures before and after and reports with evidence.
6. The lead checks the results, then stops for your yes before anything is deployed.
7. You get one answer with the verdict first, then what changed, then open questions with a recommended answer for each.

## Hand-off rules every agent follows
- Real visitor data decides pass or fail. Lab data explains why.
- Every change has a measurement before and after, on the same page and device profile.
- Two agents never edit the same file at the same time.
- Work is committed after every working step. You approve anything that is pushed, deployed, purged or published.
- Removing a tag, a plugin, an app or a file needs your yes, with a pause or a restorable option offered first.
- Missing numbers are marked as not measured, never guessed.
- Secrets and API keys are never printed, pasted or committed.
