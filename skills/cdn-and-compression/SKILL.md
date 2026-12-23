---
name: cdn-and-compression
description: CDN and compression setup that serves a site from close to every visitor and sends fewer bytes. Puts a CDN in front, caches pages at the edge, turns on Brotli or gzip and uses HTTP/2 or HTTP/3. Use when a site is slow for visitors far from the server, PageSpeed Insights says enable text compression, or when asked to set up or tune a CDN such as Cloudflare, CloudFront, Fastly or Bunny, cache HTML at the edge, purge a CDN cache, fix a low cache hit ratio, or enable gzip, Brotli, HTTP/2 or HTTP/3.
metadata:
  version: 1.0.0
---

# CDN and compression

A visitor far from the server waits for every round trip. A CDN answers from a city near them, and compression makes each answer smaller. Both are settings, not rebuilds, which makes them the cheapest speed you can buy.

**Source.** Built from the delivery rules the Rank Arrow team ([rankarrow.com](https://rankarrow.com)) follows. Compress text at the edge, serve static files with hashed names from a CDN, and keep private files off it.

## Before you start (restate in four lines)
1. Where the server is and where the visitors are.
2. Whether a CDN is already in front, and which one.
3. Which pages are the same for every visitor.
4. Who can change DNS and the CDN settings.

## Step 1. See what is there
```
curl -sI -H "Accept-Encoding: br, gzip" https://example.com/
```
Real output, trimmed to the lines that matter.
```
HTTP/1.1 200 OK
Age: 5419
cf-cache-status: HIT
Content-Encoding: br
alt-svc: h3=":443"; ma=86400
```
Read it like this. The page is compressed with Brotli. A CDN served it from its cache and has held it for 5419 seconds. HTTP/3 is on offer.

| Header | Tells you |
|---|---|
| `content-encoding` | `br` or `zstd` is best, `gzip` is fine, missing means uncompressed |
| `cf-cache-status`, `x-cache`, `x-vercel-cache` | Whether the CDN answered from its cache |
| `age` | Seconds the copy has been in the cache |
| `alt-svc` with `h3` | HTTP/3 is available |
| `vary` | What splits the cache into separate copies |

## Step 2. Compress text
| File | Compress |
|---|---|
| HTML, CSS, JavaScript, JSON, SVG, XML | Yes. Brotli first, gzip as the fallback |
| JPEG, PNG, WebP, AVIF, video, WOFF2, zip | No. They are compressed already |
| Anything under about 1 KB | No. It is not worth the work |

Nginx, with the Brotli module installed.
```nginx
gzip on;
gzip_comp_level 6;
gzip_min_length 1024;
gzip_types text/css application/javascript application/json image/svg+xml text/plain application/xml;
brotli on;
brotli_comp_level 5;
brotli_types text/css application/javascript application/json image/svg+xml text/plain application/xml;
```
Most CDNs compress for you once it is switched on. Files built ahead of time can be compressed once at the highest level and served as they are.

## Step 3. Cache at the edge
Static files are easy. Give them long lifetimes with `cache-headers` and the CDN keeps them. Pages take more care.
1. List the pages that are the same for everyone. Articles, products, categories, landing pages.
2. Send them with a shared lifetime, such as `s-maxage=600, stale-while-revalidate=86400`.
3. Skip the cache when a login or cart cookie is present.
4. Keep the cache key clean. Leave campaign parameters such as `utm_source`, `gclid` and `fbclid` out of it.
5. Clear the changed pages on publish, by address or by tag.
6. Watch the hit ratio for a week.

| Cache status | Meaning | Do |
|---|---|---|
| HIT | Served from the edge | Nothing |
| MISS | Fetched from your server, now stored | Fine once. Many in a row means the key is split |
| EXPIRED or REVALIDATED | The copy was old and was checked | Raise the lifetime if it happens too often |
| BYPASS | A rule or a cookie skipped the cache | Check which cookie |
| DYNAMIC | The CDN does not cache this type by default | Add a rule to cache HTML |

A low hit ratio almost always comes from query strings, a cookie set on every response, a `vary` header or very short lifetimes. Aim for over 90 percent on static files and over 70 percent on pages.

## Step 4. Protocols
- HTTP/2 or HTTP/3 on. With either, many small files travel over one connection, so stop spreading files across made up subdomains.
- TLS 1.3 on.
- A connection hint for the few outside hosts the first screen still needs.

## Rules that matter
- Never cache a personal page at the edge. Test logged in and logged out before you ship a page rule.
- Have the purge step ready before you raise a lifetime.
- Private files do not go on a public CDN.
- Do not compress responses that mix a secret with text the visitor controls.
- Keep the staging site out of the CDN cache and out of search.

## Check your work
Ask for the page twice and read the cache status on the second answer. Measure the first byte from two regions before and after. Read the hit ratio a week later.

## Output format
1. The header check before, for a page and one file of each type.
2. The settings changed, with where each was set.
3. The header check after.
4. First byte time from each region, before and after.
5. The purge procedure in three lines.
6. The hit ratio to expect and when to read it.

## Related skills
`cache-headers` for the lifetimes. `server-response-time` for the server behind the CDN. `image-optimization` for image resizing at the edge. `instant-navigation` for the next page.

## Limits
Say where you measured from. One machine sees one edge location. Say that the hit ratio is a reading from the CDN panel, which you may not have had access to.
