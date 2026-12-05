# `src/components/maps` — The world map

Records on a world map (§44, §61): the component, its ECharts option, marker clustering and registering the world outline.

## Files

| File | What it is |
| --- | --- |
| `cluster.ts` | Markers that would sit on top of each other, merged into one (§50). |
| `registerWorld.ts` | The world outline, registered with ECharts once per page load, and the modules the map draws with. |
| `WorldMap.tsx` | Where the records are (§44, §61). |
| `worldMapOption.ts` | The ECharts option for the world map: shaded countries, single markers and cluster bubbles. |

## Tests

`cluster.test.ts`.

## Entry points and exports

- `cluster.ts` — `overlaps`, `clusterMarkers`, `describeCluster`
- `registerWorld.ts` — `MAP_NAME`, `echarts`
- `WorldMap.tsx` — `WorldMap`
- `worldMapOption.ts` — `worldMapOption`

## Neighbours

Uses: [`src/api`](../../api/docs.md), [`src/assets`](../../assets/docs.md), [`src/components/charts`](../charts/docs.md), [`src/theme`](../../theme/docs.md).

Used by: [`src/components/dashboards/widgets/bodies`](../dashboards/widgets/bodies/docs.md), [`src/pages/MapsPage/parts`](../../pages/MapsPage/parts/docs.md), [`src/pages/OnboardingPage/previews`](../../pages/OnboardingPage/previews/docs.md).

Part of [`src/components`](../docs.md).
