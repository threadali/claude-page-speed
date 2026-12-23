---
name: nextjs-react-performance
description: Next.js and React performance tuning that makes an app load and respond faster. Chooses static or server rendering per route, ships less client JavaScript, fixes image and font loading, removes request waterfalls and cuts needless re-renders. Use when a Next.js or React site has a poor Lighthouse score or Core Web Vitals, hydration is slow, the bundle is large, a page re-renders too much or feels laggy, or when asked to optimize Next.js performance, React rendering, server components, next/image or next/font.
metadata:
  version: 1.0.0
---

# Next.js and React performance

A React app is slow in three places. It sends too much script, it waits on data it could have fetched earlier, and it redraws more than it needs to. This skill finds which of the three you have and fixes it with what the framework already gives you.

**Source.** Built from the rules the Rank Arrow team ([rankarrow.com](https://rankarrow.com)) follows on the Next.js apps we build. Render on the server by default, split script by page and never fetch in a chain what can be fetched side by side.

## Before you start (restate in four lines)
1. The framework and version, and which router.
2. Which routes are slow and on which metric.
3. Where data comes from and whether it differs per visitor.
4. How the app is hosted.

## Step 1. Measure the production build
Development mode is many times slower and proves nothing.
```
npm run build
npm run start
```
| Tool | Shows |
|---|---|
| The build output or a bundle analyzer | Script per route |
| Lighthouse on the running production build | Lab metrics per route |
| The React DevTools Profiler | Which components render, how often and why |
| The web vitals hook of the framework | Real visitor metrics per route |

## Step 2. Match the symptom
| Symptom | Cause | Fix |
|---|---|---|
| Content appears late, LCP is high | The route renders in the browser, or data is fetched after mount | Render on the server or prebuild the page. Fetch data in server components |
| The hero image is late | It is not marked as the main image | Use the image component with its priority or preload setting, and a correct `sizes` |
| Large script on first load | Client components high in the tree, heavy libraries, index file imports | Push `"use client"` down to the leaves. Load heavy parts on demand |
| Slow server response | Requests one after another | Start them together and await them together |
| The whole route is dynamic | Cookies or headers are read in a shared layout | Read them only where needed, so the rest can be static |
| Taps are slow after load | Hydration of everything, or large redraws | Fewer client components, transitions for heavy updates, windowed lists |
| Typing lags | Every key press redraws a large tree | Keep the input state local, defer the heavy part |
| The page jumps | Loading states of the wrong size, late fonts | Skeletons with the final size. The framework font loader |
| Outside scripts slow startup | Tags in the head | The framework script component with a late strategy |

## The code
Fetch side by side.
```js
// slow, the second request waits for the first
const user = await getUser(id);
const orders = await getOrders(id);

// fast
const [user, orders] = await Promise.all([getUser(id), getOrders(id)]);
```
Load a heavy client part on demand.
```jsx
import dynamic from 'next/dynamic';
const Chart = dynamic(() => import('./Chart'), {loading: () => <ChartSkeleton />});
```
Keep typing fast while a heavy list updates.
```jsx
const [query, setQuery] = useState('');
const [isPending, startTransition] = useTransition();
const [results, setResults] = useState(items);

function onChange(e) {
  setQuery(e.target.value);                                              // urgent, the input stays fast
  startTransition(() => setResults(filterItems(items, e.target.value))); // can wait
}
```
Stream the slow part and show the rest at once.
```jsx
<Suspense fallback={<ReviewsSkeleton />}>
  <Reviews productId={id} />
</Suspense>
```

## Redraws
1. Record an interaction in the Profiler and read which components rendered and why.
2. Move state down to the component that uses it.
3. Split a context that changes often from one that does not.
4. Give list items stable keys.
5. Add memoisation only where the Profiler shows wasted work. Added blindly it costs more than it saves.
6. Render long lists in a window once they pass about 100 rows.

## Rules that matter
- Measure the production build, on a slowed CPU.
- Server by default. A component becomes a client component when it needs state, effects or browser APIs, not before.
- Never cache a response that belongs to one visitor where another visitor can get it.
- Follow the patterns already in the codebase. Do not introduce a second data fetching style.
- Prop names change between major versions. Check the docs for the version in `package.json` before you write them.

## Output format
1. Script per route and lab metrics, before.
2. The cause per slow route, with evidence from the build output or the Profiler.
3. The changes, file by file.
4. The same numbers after.
5. What was tested by hand in the running production build.
6. What depends on real visitor data and when to read it.

## Related skills
`javascript-bundle-size` for the bundle itself. `fix-inp` for slow taps. `fix-lcp` for the main element. `performance-budget` to hold the line per route.

## Limits
Say the framework version you worked with. Advice for one major version can be wrong for the next, so the version is part of the answer.
