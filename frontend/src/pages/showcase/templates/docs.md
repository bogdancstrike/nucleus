# `src/pages/showcase/templates` — templates

The page layouts this template offers, and which pages use each (§61).

## Files

| File | What it is |
| --- | --- |
| `collectionLayouts.ts` | Lists, split views, matrices, boards and grids: pages that show many things. |
| `edgeLayouts.ts` | The problem page and the redirect: what a route is when it is not a page. |
| `index.ts` | The page layouts this template offers, and which pages use each (§61). |
| `types.ts` | One region of a layout's wireframe. |
| `workLayouts.ts` | Wizards, builders, canvases, search, settings, records, consoles, findings and indexes: pages that do one thing. |

## Entry points and exports

- `index.ts` — the folder's import: `LAYOUTS`, `classified`, `layoutOf`
- `collectionLayouts.ts` — `COLLECTION_LAYOUTS`
- `edgeLayouts.ts` — `EDGE_LAYOUTS`
- `workLayouts.ts` — `WORK_LAYOUTS`

## Neighbours


Used by: [`src/pages/showcase/TemplatesPage`](../TemplatesPage/docs.md), [`src/test/devices`](../../../test/devices/docs.md).

Part of [`src/pages/showcase`](../docs.md).
