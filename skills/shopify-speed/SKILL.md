---
name: shopify-speed
description: Shopify speed optimization that measures what the theme, the apps and third party scripts each cost. Trims app code left in the theme, fixes hero images and sliders, loads sections and scripts only where they are used and keeps Liquid render time low. Use when a Shopify store is slow, the Shopify speed score or Core Web Vitals are poor, a theme change or an app slowed the store, or when asked to speed up Shopify, optimize a Shopify theme or find which app slows the store.
metadata:
  version: 1.0.0
---

# Shopify speed

On Shopify the servers, the CDN and the checkout are not yours to tune, and they are already fast. What is yours is the theme, the apps and the media. That is where a slow store is slow.

**Source.** Built from the store speed work the Rank Arrow team ([rankarrow.com](https://rankarrow.com)) does for shop owners, where the list of installed apps usually explains the speed report.

## Before you start (restate in four lines)
1. The theme and whether it has been customised.
2. The installed apps and which ones the owner still uses.
3. The pages that earn. Home, collection, product.
4. Who approves removing an app.

## Step 1. Measure
- The web performance report in the Shopify admin shows real visitor LCP, INP and CLS per page type.
- A lab run on the home page, the top collection and the top product.
- The page check script from `page-speed-audit` on the same three.

## Step 2. Work in this order
| Step | Check | Fix |
|---|---|---|
| Apps | Scripts on the page from hosts that belong to apps | Remove apps that are not used. Turn off app embeds that are not needed in the theme editor |
| App leftovers | Snippets and script tags from apps that were uninstalled | Search the theme code for the app name and remove what is left |
| Main image | A slideshow as the first section, or a hero that is lazy loaded | One static hero, loaded eagerly with high priority |
| Images | Images without widths, or one large size for every screen | Let the theme request the right width |
| Scripts | Scripts in the head without `defer`, a library the theme no longer needs | Defer them. Load section scripts inside the section |
| Fonts | Several custom families | One or two, with a swap rule, or system fonts |
| Liquid | Loops over all products, many sections on one page | Paginate, limit, simplify |
| Pixels | Tracking scripts pasted into the theme | Move them to customer events, where they run apart from the page |
| Video | A video file as the hero | A poster first. Use `video-and-embeds` |

## The code
A hero image that the browser finds early.
```liquid
{{ section.settings.image | image_url: width: 1600 | image_tag:
   widths: '400, 800, 1200, 1600', sizes: '100vw',
   loading: 'eager', fetchpriority: 'high', alt: section.settings.image.alt }}
```
Every other image.
```liquid
{{ product.featured_image | image_url: width: 800 | image_tag:
   widths: '200, 400, 800', sizes: '(min-width: 990px) 25vw, 50vw', loading: 'lazy' }}
```
Eager for the first sections, lazy for the rest.
```liquid
{% if section.index <= 2 %}{% assign img_loading = 'eager' %}{% else %}{% assign img_loading = 'lazy' %}{% endif %}
```
A script and a stylesheet that load only with their section.
```liquid
{{ 'section-reviews.css' | asset_url | stylesheet_tag }}
<script src="{{ 'section-reviews.js' | asset_url }}" defer></script>
```
A font with a swap rule.
```liquid
{{ settings.type_body_font | font_face: font_display: 'swap' }}
```

## Price an app
1. Duplicate the live theme.
2. In the copy, switch off one app embed or remove its snippet.
3. Run the lab test three times on the preview and compare with the live theme.
4. Show the owner the cost next to what the app earns.

## Rules that matter
- Edit a copy of the theme. Preview it, measure it, then publish. The old theme stays as the way back.
- Removing an app needs the owner's yes. It may hold data or a subscription.
- Uninstalling an app does not always remove its code from the theme. Check.
- The Shopify image service already picks a modern format. Your job is the right width and the right loading.
- You cannot change what Shopify puts in the head through `content_for_header`. Do not try.
- One change, one measurement.

## Output format
1. Real visitor numbers per page type, before.
2. The app table. App, what it adds to the page, cost, still used or not, decision.
3. Theme changes, each with the file and the reason.
4. Lab numbers before and after on the theme copy.
5. What waits for the owner. App removals, theme publish.
6. The date to read real visitor data after publishing.

## Related skills
`page-speed-audit` for the first look. `fix-lcp` for the main image. `third-party-scripts` for pixels and widgets. `image-optimization` for sizes.

## Limits
Say which theme copy you measured. Preview links can behave a little differently from the live store, so confirm on live after publishing.
