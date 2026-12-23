---
name: wordpress-speed
description: WordPress speed optimization in the order that pays most. Covers hosting and PHP, page caching, plugin and theme weight, images, fonts, the database and third party scripts, with the check for each step and without stacking overlapping optimization plugins. Use when a WordPress or WooCommerce site is slow, fails Core Web Vitals or has a low PageSpeed score, the admin is slow, or when asked to speed up WordPress, configure a caching plugin such as WP Rocket, LiteSpeed Cache or W3 Total Cache, or find the plugin that slows the site.
metadata:
  version: 1.0.0
---

# WordPress speed

A slow WordPress site is usually slow for three reasons at once. No page cache, too much loaded on every page, and images nobody resized. This skill works through the causes in the order that pays most and stops when the site passes.

**Source.** Built from the WordPress speed work the Rank Arrow team ([rankarrow.com](https://rankarrow.com)) does for clients. Most of the sites we look after run on WordPress.

## Before you start (restate in four lines)
1. The host and plan, the PHP version and whether there is a staging copy.
2. The theme, the page builder and the number of active plugins.
3. Which cache and optimization plugins are active, and whether a CDN is in front.
4. Whether it is a shop. WooCommerce changes what can be cached.

## The order of work
| Step | Check | Fix |
|---|---|---|
| 1. Baseline | Real visitor numbers and a lab run for the home page, a post, a product and the cart | Write them down |
| 2. Server | First byte with the cache skipped, using a random query string. Over 600 ms is a server problem | A supported PHP version, the code cache on, enough PHP workers, an object cache for shops and member sites, or a better host |
| 3. Page cache | Response headers show a cache hit on the second request | One page cache. Leave out cart, checkout and account. Warm it after a purge |
| 4. One optimizer | Two plugins that both minify, combine or lazy load | Keep one. Overlap breaks pages and slows them |
| 5. Plugins | What each plugin loads on the front end, and how long its queries take | Remove the unused. Load the rest only where needed |
| 6. Theme and builder | Element count and CSS and script weight on a plain page | Builder performance settings on, fewer nested sections, or a lighter theme |
| 7. Images | Main image lazy loaded, missing sizes, full size uploads in content | Use `image-optimization`. Keep the main image out of lazy loading |
| 8. Fonts | Fonts from another host, many weights | Host them locally. Use `web-font-loading` |
| 9. Database | Size of autoloaded options, expired transients, old revisions | Clean with a backup first |
| 10. Background work | Heartbeat calls and cron runs on page views | A real server cron, a slower heartbeat |
| 11. Outside scripts | Tag manager, chat, pixels | Use `third-party-scripts` |
| 12. Delivery | Compression, cache lifetimes, CDN | Use `cdn-and-compression` and `cache-headers` |

## Useful checks
Autoloaded options. WordPress loads these on every request, and its own health check warns above 800 KB.
```sql
SELECT ROUND(SUM(LENGTH(option_value)) / 1024) AS autoload_kb
FROM wp_options WHERE autoload IN ('yes', 'on', 'auto', 'auto-on');

SELECT option_name, ROUND(LENGTH(option_value) / 1024) AS kb
FROM wp_options WHERE autoload IN ('yes', 'on', 'auto', 'auto-on')
ORDER BY kb DESC LIMIT 20;
```
From the command line.
```
wp plugin list --status=active
wp transient delete --expired
wp cache flush
```
Load a plugin's files only on the page that uses it.
```php
add_action('wp_enqueue_scripts', function () {
    if (!is_page('contact')) {
        wp_dequeue_script('contact-form-7');
        wp_dequeue_style('contact-form-7');
    }
}, 100);
```
The handle names differ per plugin. Read them from the page source or from a query monitor plugin.

## Find the slow plugin
1. On staging, install a query monitor plugin and open a slow page. It lists queries and time per plugin.
2. Turn plugins off one at a time and measure the first byte with the cache skipped.
3. Check what each plugin adds to the front end. View the page source and count its scripts and styles.

## Shop specifics
- Cart, checkout and account are never page cached.
- A script that refreshes the cart on every page view is a common cost. Switch it off on pages with no cart.
- Product images come in many sizes. Regenerate them after a theme change.
- An object cache pays for itself on a shop.

## Rules that matter
- Work on staging. Take a backup before any database cleaning.
- One change, one measurement.
- One page cache and one optimizer. More is slower.
- A setting that delays all scripts until the first tap makes the lab score jump and can make the first tap slow and break menus. Test the real page with real taps.
- Deleting a plugin or its data needs the owner's yes. Deactivate first.
- An inactive plugin costs nothing in speed. Remove it for safety, not for speed.

## Output format
1. The baseline table.
2. Findings per step, with the evidence.
3. What was changed, in order, and the number after each change.
4. The plugin table. Plugin, what it loads, cost, keep or load only where needed or remove.
5. What needs the host or the owner.
6. The numbers after, and the date to read real visitor data.

## Related skills
`page-speed-audit` for the first look. `server-response-time` for the server. `fix-lcp`, `fix-inp` and `fix-cls` for each failing metric. `third-party-scripts` for tags.

## Limits
Say whether you worked on staging or live, and what you could not reach, such as the server settings on shared hosting.
