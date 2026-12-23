---
name: cache-headers
description: Browser caching setup that makes repeat visits and second page views near instant. Gives every kind of file the right Cache-Control header, with a year for versioned files, revalidation for pages and no accidental no-store, and includes a script that lists the cache rule of a page and each file it loads. Use when PageSpeed Insights says use efficient cache lifetimes or serve static assets with an efficient cache policy, returning visitors download everything again, a deploy still shows old files, or when asked about Cache-Control, ETag, immutable or stale-while-revalidate.
metadata:
  version: 1.0.0
---

# Cache headers

The fastest request is the one that is never made. With the right headers a returning visitor downloads the page and nothing else. With the wrong ones they download everything again, or worse, keep an old file for a year.

**Source.** Built from the caching rules the Rank Arrow team ([rankarrow.com](https://rankarrow.com)) sets on the sites we build. Hashed file names, a long cache for those files, and pages that always check for a fresh copy.

## Before you start (restate in four lines)
1. Where headers are set. The web server, the CDN, the framework or the host panel.
2. Whether file names change when the content changes.
3. Which pages are the same for everyone and which are personal.
4. How a release goes out and how the CDN is cleared.

## The check script
```
python scripts/cache_check.py https://example.com/
python scripts/cache_check.py https://example.com/ --max-assets 60 --json
```
It reads the page, then asks for the headers of each script, stylesheet, image and preloaded font, and judges each against the recipe below. Standard library only. It changes nothing. Real output.

```
Cache check: https://example.com/

      kind   max-age  flags                        file
INFO  page   none                                  /
      -> no rule, so browsers guess. Say no-cache, or a short max-age with a longer s-maxage for the CDN
      CDN says cf-cache-status=HIT
WARN  script none                                  /s.js
      -> no max-age. The browser guesses from Last-Modified

0 pass, 1 warn, 0 fail, 1 info. 1 of 1 files checked
```

## The recipe
| File | Header | Why |
|---|---|---|
| Script, style, font or image with a hash or version in its name | `Cache-Control: public, max-age=31536000, immutable` | A new version gets a new name, so the old one can live for a year |
| Public page | `Cache-Control: no-cache` | The browser keeps it and checks it is still current on each visit |
| Public page behind a CDN | `Cache-Control: public, max-age=0, s-maxage=600, stale-while-revalidate=86400` | Browsers stay fresh, the CDN serves from its edge and refreshes in the background |
| Static file with a fixed name, such as a logo | `Cache-Control: public, max-age=86400` with an ETag | Long enough to help, short enough to update |
| Personal page, such as a cart or an account | `Cache-Control: private, no-cache` | Never stored by a shared cache |
| Page with sensitive data | `Cache-Control: no-store` | Never stored at all |

## The words
| Word | Meaning |
|---|---|
| `max-age` | Seconds a copy counts as fresh |
| `s-maxage` | The same, for shared caches such as a CDN only |
| `no-cache` | Keep a copy, and ask the server before each use |
| `no-store` | Keep no copy. It also stops the instant back button |
| `immutable` | Never ask again while the copy is fresh, not even on reload |
| `stale-while-revalidate` | Serve the old copy now and fetch a new one in the background |
| `ETag`, `Last-Modified` | Let the server answer "not changed" with no body |
| `private`, `public` | Whether a shared cache may keep it |

## Set the headers
These examples expect the build tool to put its hashed files in `/assets/`. Change the folder to match yours.

Nginx.
```nginx
location /assets/ {
    add_header Cache-Control "public, max-age=31536000, immutable";
}
location / {
    add_header Cache-Control "no-cache";
}
```
Apache, in the server or virtual host config.
```apache
<IfModule mod_headers.c>
  <Location "/assets/">
    Header set Cache-Control "public, max-age=31536000, immutable"
  </Location>
  <FilesMatch "\.html$">
    Header set Cache-Control "no-cache"
  </FilesMatch>
</IfModule>
```
With only `.htaccess` access, put the year long `Header set` line in a `.htaccess` file inside the assets folder.

A headers file on a static host.
```
/assets/*
  Cache-Control: public, max-age=31536000, immutable
```
Use the year long rule only for files whose names change with their content. Build tools do this for you with names like `app.3f2a9c1b.js`.

## Mistakes that cost the most
| Mistake | What happens |
|---|---|
| A year long cache on a name that never changes | Returning visitors keep the old file. The only cure is a new name |
| `no-store` on everything, often a framework default | Every view downloads everything and the back button reloads |
| No header at all | The browser guesses, differently per file |
| A long `max-age` on pages | Visitors see yesterday's page |
| A cookie on static files | Most CDNs refuse to cache them |
| Version in a query string only | Some proxies ignore it. A version in the file name always works |

## Rules that matter
- Versioned names first, long cache second. Never the other way round.
- Clear the CDN on release for anything without a versioned name.
- Personal pages are never public.
- Check after every server or host change. Headers are lost in migrations more often than anything else.

## Check your work
Run the script again. Then reload the page with the network panel open. Files show as served from disk or memory cache, and the page itself answers 304 or comes fresh.

## Output format
1. The script output before.
2. The recipe applied per file group, with the exact config added and where.
3. The script output after.
4. How releases reach visitors now. New names, purge steps.
5. Pages or files left out on purpose, such as personal pages.

## Related skills
`cdn-and-compression` for the edge cache. `instant-navigation` for the back button. `javascript-bundle-size` for hashed chunk names. `server-response-time` for caching pages on the server.

## Limits
The script sees what an anonymous first visit gets. Logged in pages and files added by script later are not checked. Say which address you ran it on.
