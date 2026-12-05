# `src/components/graph/ForceGraph` — ForceGraph

A graph of records drawn with D3 (§50): the picture, its views and the hands on it. The toolbar, menus and settings around it are in [`GraphWorkbench`](../GraphWorkbench/docs.md).

## Files

| File | What it is |
| --- | --- |
| `camera.ts` | Zoom and pan, and the eased moves the toolbar asks for: fit, zoom in and out, centre on a node |
| `draw.ts` | Draw the graph into the SVG (links with arrowheads and names, nodes with labels and pins) and start the simulation; redraws start from where each node already was |
| `exportImage.ts` | The picture as a PNG, with the theme's colours resolved onto a copy before it is serialised |
| `index.tsx` | The component: measures its box, draws, applies dimming and the picked ring, and exposes a `GraphController` ref |
| `interact.ts` | Left click picks, double click opens, right click / menu key / Shift+F10 asks for the menu, hover lights neighbours, drag moves and pins |
| `layouts.ts` | Pure layout maths: degrees, neighbours, ordering, hops from the centre, and the circle, radial, tree and cluster-centre arrangements |
| `layouts.test.ts` | Tests for the layout maths |
| `physics.ts` | The simulation per view: forces for organic and clusters, a pull to each node's place for radial, tree and circle |
| `types.ts` | What it draws, the views, orders and settings, and the controller |

## Entry points and exports

- `index.tsx` — the folder's import: `ForceGraph`, `DEFAULT_SETTINGS`, and the types
- `camera.ts` — `camera`, `NEAR`
- `draw.ts` — `drawGraph`
- `exportImage.ts` — `svgToPng`
- `interact.ts` — `interact`
- `layouts.ts` — `degrees`, `neighbours`, `ordered`, `hops`, `circle`, `radial`, `hierarchy`, `clusterCentres`
- `physics.ts` — `simulate`, `targets`
- `types.ts` — `DEFAULT_SETTINGS`

## Neighbours

Used by: [`src/components/graph`](../docs.md), [`src/components/graph/GraphWorkbench`](../GraphWorkbench/docs.md), [`src/components/relationships/NetworkView`](../../relationships/NetworkView/docs.md).

Part of [`src/components/graph`](../docs.md).
