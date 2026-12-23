---
name: instant-navigation
description: Instant page navigation with the Speculation Rules API and the back and forward cache. Prefetches or prerenders the links a visitor is likely to open, keeps pages eligible for bfcache and adds view transitions, so the next page opens at once. Use when moving between pages feels slow, PageSpeed Insights says the page prevented back or forward cache restoration, or when asked to prefetch or prerender links, add speculation rules, fix bfcache, or make a multi page site feel as fast as a single page app.
metadata:
  version: 1.0.0
---

# Instant navigation

Most speed work makes the first page faster. This skill makes the second page and the back button feel instant, which is where visitors spend most of their time on a site.

**Source.** Built from the navigation setup the Rank Arrow team ([rankarrow.com](https://rankarrow.com)) uses on content and shop sites, where the second page view decides whether a visitor stays.

## Before you start (restate in four lines)
1. The kind of site. Content, shop, app.
2. Links that change something when opened, such as log out or add to cart links.
3. How analytics and ads count a page view.
4. How much extra load the server can take.

## Three layers, cheapest first
| Layer | What it does | Cost |
|---|---|---|
| Back and forward cache | The browser keeps the whole page in memory and restores it on back or forward | Free. It is on unless the page blocks it |
| Prefetch | Downloads the HTML of a likely next page | A little bandwidth |
| Prerender | Loads and renders the next page in the background | More data and server load |

## Layer 1. Keep the back and forward cache
Open Chrome DevTools, Application, Back/forward cache, and run the test. It lists what blocks it.

| Blocker | Fix |
|---|---|
| An `unload` event listener, often inside an old script or tag | Use `pagehide` |
| `Cache-Control: no-store` on the page | Use `no-cache` unless the page holds sensitive data |
| An open connection, such as a web socket | Close it on `pagehide`, reopen it on `pageshow` |
| A window opened without `rel="noopener"` | Add it |

A restored page may show old data. Refresh the parts that can go stale.
```js
addEventListener('pageshow', (event) => {
  if (event.persisted) refreshCartCount();
});
```

## Layer 2 and 3. Speculation rules
```html
<script type="speculationrules">
{
  "prerender": [{
    "where": { "and": [
      { "href_matches": "/*" },
      { "not": { "href_matches": ["/cart*", "/checkout*", "/account*", "/logout*", "/*\\?*"] } },
      { "not": { "selector_matches": ".no-prerender, [rel~=nofollow]" } }
    ]},
    "eagerness": "moderate"
  }],
  "prefetch": [{
    "where": { "href_matches": "/*" },
    "eagerness": "conservative"
  }]
}
</script>
```
| Eagerness | Starts when |
|---|---|
| `conservative` | The visitor presses down on the link |
| `moderate` | The pointer rests on the link for a moment, or on press on a phone |
| `eager` | With little or no signal |
| `immediate` | As soon as the rule is read |

The last pattern in the exclusion list leaves out every address that carries a query string. Start with prefetch at `conservative`, measure, then try prerender at `moderate`. Browsers that do not know the rules ignore them, so nothing breaks. For those browsers one `<link rel="prefetch" href="/next-page">` for the single most likely next page is a safe extra.

## What must never be speculated
- Any link that changes something on a plain visit. Log out, add to cart, delete, vote, switch language with a cookie.
- Pages that count something when rendered, unless the counting waits for the visitor.
```js
if (document.prerendering) {
  document.addEventListener('prerenderingchange', startAnalytics, {once: true});
} else {
  startAnalytics();
}
```
The server sees a `Sec-Purpose` header on these requests and can refuse them for pages that are costly to build.

## View transitions
When pages open instantly, a short cross fade hides the cut between them.
```css
@view-transition { navigation: auto; }
```
It works between pages of the same site in browsers that support it and does nothing elsewhere.

## Rules that matter
- Exclude first, then speculate. One prerendered log out link is worse than no prerender at all.
- Check that page views, ad views and conversions are counted once, when the visitor arrives.
- Do not prerender every link on the page. Browsers cap it and your server pays for it.
- Respect data saving. Browsers already skip speculation when the visitor asked to save data or the battery is low.

## Check your work
In Chrome DevTools, Application, Speculative loads shows what was prefetched or prerendered and what failed. Run the back and forward cache test again. In real visitor data, look at the share of navigations served from the back and forward cache and from prerender, and at LCP for those.

## Output format
1. The back and forward cache test result before, with each blocker and its source.
2. The fixes for the blockers.
3. The speculation rules, with the exclusions and why each is there.
4. Proof that analytics counts once.
5. What you saw in the Speculative loads panel.
6. What to read in real visitor data in four weeks.

## Related skills
`cache-headers` for the no-store question. `third-party-scripts` when a tag adds the `unload` listener. `core-web-vitals-report` to see the effect on real LCP. `smooth-animations` for motion during transitions.

## Limits
Speculation rules work in Chromium browsers today. Say that the gain applies to those visitors and that the back and forward cache fix helps everyone.
