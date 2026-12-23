---
name: server-response-time
description: TTFB fix for a slow server response. Splits Time to First Byte into redirects, connection setup and server think time, then cuts the slowest part with page caching, a CDN, faster database queries and fewer blocking calls. Use when TTFB is over 800 milliseconds, PageSpeed Insights says reduce initial server response time or flags document request latency, pages are slow before anything shows, the backend or an API is slow, or when asked to reduce TTFB or server response time.
metadata:
  version: 1.0.0
---

# Server response time

Nothing can appear before the first byte arrives. When the server takes two seconds to answer, no image or script fix will make the page pass. This skill measures where the wait is and removes it.

**Source.** Built from the server side rules the Rank Arrow team ([rankarrow.com](https://rankarrow.com)) follows on every site and app we build. Measure before and after, and do not add a tool that solves no measured problem.

## Before you start (restate in four lines)
1. The pages that are slow and whether they differ per visitor.
2. The stack and the host. Language, framework, database, where the server sits.
3. Where the visitors are.
4. What is already there. Page cache, object cache, CDN.

## Step 1. Measure the parts
```
curl -s -o /dev/null -L -w "dns %{time_namelookup}  connect %{time_connect}  tls %{time_appconnect}  first byte %{time_starttransfer}  total %{time_total}  redirects %{num_redirects}\n" https://example.com/
```
Real output, run twice.
```
dns 0.617495  connect 0.636929  tls 0.701180  first byte 0.951646  total 1.318999  redirects 0
dns 0.420983  connect 0.442008  tls 0.494289  first byte 0.516696  total 0.617655  redirects 0
```
Server think time is first byte minus tls. Here it is 0.25 s on the first run and 0.02 s on the second, which is what a warm cache looks like. Run it five times. Then add a random query string such as `?x=123` to skip the page cache and see what the application itself needs.

| Part | Too long when | Fix |
|---|---|---|
| Redirects | Any | Link to the final address. One hop from http to https at most |
| DNS | Over 100 ms | A faster DNS provider |
| Connect and TLS | Over 200 ms | A CDN near the visitor, HTTP/3, TLS 1.3 |
| Server think time | Over 200 ms cached, over 600 ms uncached | The steps below |

To see inside the think time, let the application report it.
```
Server-Timing: db;dur=120, app;dur=80, cache;desc=MISS
```
The browser shows this header in the network panel next to the request.

## Step 2. Fix in this order
1. **Cache whole pages** for visitors who are not logged in, at the server or at the CDN edge. This is the largest win on most sites. Check what breaks it.
   | Cache breaker | Fix |
   |---|---|
   | A cookie set on every response | Set it only when needed |
   | Ad and campaign parameters such as `gclid`, `fbclid` and `utm_source` | Leave them out of the cache key |
   | `Vary` on cookie or user agent | Remove it or narrow it |
   | A framework default of private or no-store | Set the header yourself for public pages |
2. **Put a CDN in front.** Use `cdn-and-compression`.
3. **Fix slow queries.** Log the queries of one request. Look for the same query repeated per row, missing indexes and lists without a page size. Add indexes from a real query plan, not from a guess.
4. **Cache hot data** in memory, such as Redis. Every key includes the user or tenant it belongs to. Every key has an expiry and is cleared on write. The app still works when the cache is down.
5. **Move slow work out of the request.** Email, image processing, reports and webhooks go to a queue.
6. **Tame outside calls.** Set timeouts, run independent calls in parallel, cache their answers. Never let a page wait on a slow outside API.
7. **Check the runtime.** A current language version, compiled code cache on, enough workers, a database connection pool sized below the database limit, no cold starts on the pages that matter.
8. **Send the head early.** Stream the HTML so the browser can start on the stylesheet while the server works on the body.

## Targets
| Measure | Target |
|---|---|
| TTFB for real visitors, 75th percentile | 800 ms or less |
| Cached page at the server | Under 200 ms |
| Uncached page at the server | Under 600 ms |
| Queries per page | Dozens at most, none repeated per row |

## Rules that matter
- Measure the uncached path too. A cache hides a slow application until the cache is cold.
- Never cache a personal page for everyone. Carts, accounts and anything behind a login stay private.
- Plan how the cache is cleared on publish before you set long lifetimes.
- Record the numbers before and after each change.
- Do not compress responses that mix secrets with text the visitor controls.

## Output format
1. The timing table for each page, cached and uncached, with the number of runs and where they ran from.
2. The slowest part and the evidence.
3. The fixes in order, each with the expected gain and the risk.
4. What changed and the timings after.
5. What needs access you did not have, such as the database or the host panel.

## Related skills
`cdn-and-compression` for the edge. `cache-headers` for the browser side. `fix-lcp` once the server is fast. `wordpress-speed` when the server is WordPress.

## Limits
Timings depend on where they are measured from. Say the location, the number of runs and whether the page cache was warm.
