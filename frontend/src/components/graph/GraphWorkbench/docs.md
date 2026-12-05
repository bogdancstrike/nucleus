# `src/components/graph/GraphWorkbench` — GraphWorkbench

A graph to work with, not only to look at (§50): views, ordering, settings, reset, search, legend, right-click menus, a card for the picked node, full screen and a picture — around [`ForceGraph`](../ForceGraph/docs.md).

* **Views** — organic, clusters, radial, tree, circle — and an **order** for the placed ones, kept in the address (`?gview=&gorder=`, prefix configurable) so Back and a pasted link return to the same picture.
* **Left click** picks a node and opens its card; **double click** opens it (the page's handler, else its first action); **right click**, the menu key or Shift+F10 opens a menu with the page's actions for that record and the picture's own — centre, neighbours only, pin, hide, hide the group, copy the name. Right click on the background: fit, lay out again, unpin, show what was hidden, save a picture.
* **Settings** (names, size, spacing, link names, arrows, pin on drop, hover neighbourhoods) are kept on this device for every graph (`nu:1:graph.settings`).
* **Reset** brings back everything hidden, drops the pins and lays the picture out again.

## Files

| File | What it is |
| --- | --- |
| `GraphWorkbench.test.tsx` | Tests: views in the address, card, double click, both menus, neighbourhood, keyboard menu, legend, settings, full screen, search |
| `index.tsx` | The workbench: toolbar, stage with the graph, card and menu, legend and hint |
| `Legend.tsx` | The groups on the picture, each a switch to hide and show it |
| `NodeCard.tsx` | The picked node: its links, its neighbours a click away, and the page's actions |
| `NodeMenu.tsx` | The right-click menu, on a node or on the background |
| `SettingsPanel.tsx` | How the graph is drawn, kept for next time |
| `Toolbar.tsx` | View, order, find a node, zoom, fit, reset, settings, picture and full screen |
| `useWorkbench.ts` | The state: view and order in the address, settings on the device, what is hidden, the open menu |

## Entry points and exports

- `index.tsx` — the folder's import: `GraphWorkbench`, `GraphAction`
- `Legend.tsx` — `Legend`
- `NodeCard.tsx` — `NodeCard`
- `NodeMenu.tsx` — `NodeMenu`, `GraphAction`
- `SettingsPanel.tsx` — `SettingsPanel`
- `Toolbar.tsx` — `Toolbar`, `VIEW_LABELS`
- `useWorkbench.ts` — `useWorkbench`, `VIEWS`, `ORDERS`

## Neighbours

Uses: [`src/components/graph/ForceGraph`](../ForceGraph/docs.md), [`src/hooks`](../../../hooks/docs.md), [`src/lib`](../../../lib/docs.md), [`src/styles`](../../../styles/docs.md).

Used by: [`src/components/graph`](../docs.md), [`src/components/relationships/NetworkView`](../../relationships/NetworkView/docs.md).

Part of [`src/components/graph`](../docs.md).
