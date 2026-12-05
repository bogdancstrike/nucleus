# `src/components/genui/media` — Places, maps and photos

The generative components that show *where* and *what*: `Places` (photo cards plus a map), `Map` (numbered pins) and `Gallery` (photos). Photos come from Wikipedia summaries — only https images on wikimedia hosts are drawn — and the map is the insight `PlaceMap` (Leaflet, OpenStreetMap tiles).

## Files

| File | What it is |
| --- | --- |
| `components.tsx` | The OpenUI definitions of Places, Map and Gallery |
| `wiki.ts` | Wikipedia summary fetch with a cache, `safeImage` (https wikimedia only), `useWiki` |

## Tests

`Media.test.tsx`.

## Entry points and exports

- `components.tsx` — `mediaComponents`
- `wiki.ts` — `WikiSummary`, `summaryUrl`, `fetchSummary`, `safeImage`, `useWiki`, `clearWikiCache`

## Neighbours

Uses: [`src/components/insights`](../../insights/docs.md).

Used by: [`src/components/genui`](../docs.md).

Part of [`src/components/genui`](../docs.md).
