---
name: javascript-bundle-size
description: JavaScript bundle size reduction. Measures what each bundle holds, removes unused and duplicate code, splits by route, loads heavy parts on demand and swaps large libraries for small ones. Use when a JavaScript bundle is too big, PageSpeed Insights says reduce unused JavaScript, minify JavaScript or avoid legacy JavaScript, the build warns about chunk size, or when asked to reduce bundle size, add code splitting or lazy loading, tree shake, or analyze a webpack, Vite, Rollup or Next.js bundle.
metadata:
  version: 1.0.0
---

# JavaScript bundle size

Every KB of script is downloaded, parsed and run before the page can respond. On a mid range phone that costs far more than it does on your laptop. This skill finds what is in the bundle and takes out what the first screen does not need.

**Source.** Built from the build rules the Rank Arrow team ([rankarrow.com](https://rankarrow.com)) follows. Split script by page, load heavy parts on demand, and remove a dependency only after the build and the tests prove it is unused.

## Before you start (restate in four lines)
1. The bundler and the framework.
2. The size today. Compressed KB on the first view of the main templates.
3. What must work on the first screen and what can wait.
4. Which browsers the site must support.

## Step 1. Measure
| Tool | Shows |
|---|---|
| The build output | Size per chunk and per route |
| A bundle map, such as `npx vite-bundle-visualizer` or `npx source-map-explorer "dist/assets/*.js"` | Which package takes which share |
| The Coverage tab in Chrome DevTools | How much of each file ran during load |
| Lighthouse | Unused, duplicated and legacy script by file |

Write down compressed sizes. That is what travels. A good line for the first view is under 300 KB compressed, and a content site should sit well below it. Look hard at any single chunk over 100 KB.

## Step 2. Cut
| Finding | Fix |
|---|---|
| A whole library for one function | Import the single function, or use what the platform gives you. Dates and number formats are built into the browser |
| A heavy part that is not on the first screen, such as a chart, an editor, a map or a dialog | Load it on demand |
| The same package twice in two versions | Run `npm ls <package>`, align the versions, then `npm dedupe` |
| Code compiled for browsers nobody uses | Set the browser targets to current versions and drop blanket polyfills |
| Index files that export everything, which defeats tree shaking | Import from the file itself. Mark the package free of side effects |
| All languages or all icons bundled | Load one language. Import icons one by one |
| Development code in the production build | Check the production mode and that source maps are separate files |
| Code for features and tests that ended | Delete it |
| Everything in one file | Split per route, and keep shared libraries in their own stable chunk |

Load on demand, plain JavaScript.
```js
button.addEventListener('click', async () => {
  const {openEditor} = await import('./editor.js');
  openEditor();
});
```
Load on demand, React.
```jsx
import {lazy, Suspense} from 'react';
const Chart = lazy(() => import('./Chart'));

<Suspense fallback={<ChartSkeleton />}>
  <Chart data={data} />
</Suspense>
```
The fallback has the size of the real part, so nothing jumps when it arrives.

## Step 3. Load what is left the right way
| Script | Attribute |
|---|---|
| Your own bundle | `defer`, or `type="module"` |
| An independent outside script | `async` |
| Anything in the head with neither | Fix it. It blocks the first paint |

## Rules that matter
- Remove a dependency only after you have checked dynamic imports, run the build and run the tests.
- Measure compressed size, before and after, per chunk.
- Do not split into a hundred tiny chunks. Requests have a cost too.
- Keep file names tied to content, so unchanged chunks stay cached across releases.
- A smaller bundle that breaks a feature is not a win. Open the page and use it.

## Check your work
Build again and compare the table. Open the main templates, use every feature that now loads on demand and watch the console for failed chunks. Then compare lab blocking time before and after.

## Output format
1. The size table before. Chunk, compressed KB, largest packages inside.
2. Each change with the KB it saved.
3. The size table after and the totals.
4. Blocking time or INP before and after.
5. What was tested by hand, and what was left alone and why.

## Related skills
`fix-inp` when script makes taps slow. `third-party-scripts` for script you do not bundle. `nextjs-react-performance` for framework specifics. `performance-budget` to stop the bundle growing back.

## Limits
Say which build and which routes you measured. A package that looks unused can still be loaded by name at run time, so list anything you removed.
