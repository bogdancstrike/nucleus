# `src/pages/showcase/TemplatesPage` — TemplatesPage

`/showcase/templates` — the page shapes this template offers (§61).

## Files

| File | What it is |
| --- | --- |
| `CreateCard.tsx` | One create shape, with the flows that use it. |
| `index.tsx` | `/showcase/templates` — the page shapes this template offers (§61). |
| `LayoutCard.tsx` | Exports `LayoutCard`. |
| `SplitPreview.tsx` | The split view, in miniature (§62). |
| `StarterCard.tsx` | Whether the element has come near the viewport — once true, it stays true. |
| `StarterGallery.tsx` | The starter templates: a group filter, a card per starter, and the open one full size. |
| `StarterModal.tsx` | The template, full size, with its source and a copy. |
| `templateCopy.ts` | How a route reads as a link label — the address, which is what somebody types. |
| `Wireframe.tsx` | A layout's shape, drawn from its declaration. |

## Entry points and exports

- `index.tsx` — the folder's import: `routeLabel`, `summary`, `default (TemplatesPage)`
- `CreateCard.tsx` — `CreateCard`
- `LayoutCard.tsx` — `LayoutCard`
- `SplitPreview.tsx` — `SplitPreview`
- `StarterCard.tsx` — `Thumb`, `StarterCard`
- `StarterGallery.tsx` — `StarterGallery`
- `StarterModal.tsx` — `StarterModal`
- `templateCopy.ts` — `PREVIEW_ROWS`, `routeLabel`, `summary`
- `Wireframe.tsx` — `Wireframe`

## Neighbours

Uses: [`src/app`](../../../app/docs.md), [`src/commands`](../../../commands/docs.md), [`src/components`](../../../components/docs.md), [`src/framework`](../../../framework/docs.md), [`src/hooks`](../../../hooks/docs.md), [`src/lib`](../../../lib/docs.md), [`src/pages/showcase/creates`](../creates/docs.md), [`src/pages/showcase/docs`](../docs/docs.md), [`src/pages/showcase/templates`](../templates/docs.md).

Used by: [`src/app/routes`](../../../app/routes/docs.md).

Part of [`src/pages/showcase`](../docs.md).
