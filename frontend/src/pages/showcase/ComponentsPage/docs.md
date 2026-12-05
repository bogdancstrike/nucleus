# `src/pages/showcase/ComponentsPage` — ComponentsPage

`/showcase/components` — the shared components, demonstrated live (§60).

## Files

| File | What it is |
| --- | --- |
| `DocIndex.tsx` | The components by group, each a jump to its section; the one on screen is marked. |
| `DocSection.tsx` | Prose with `backticks` set as inline code. |
| `index.tsx` | `/showcase/components` — the shared components, demonstrated live (§60). |
| `inventory.ts` | Every shared component file, from the directory itself. |
| `useComponentsPage.tsx` | The search in the address, the section on screen, folded groups, and the palette. |

## Entry points and exports

- `index.tsx` — the folder's import: `coverage`, `inventory`, `default (ComponentsPage)`
- `DocIndex.tsx` — `DocIndex`
- `DocSection.tsx` — `DocSection`
- `inventory.ts` — `inventory`, `coverage`
- `useComponentsPage.tsx` — `useComponentsPage`

## Neighbours

Uses: [`src/commands`](../../../commands/docs.md), [`src/components`](../../../components/docs.md), [`src/lib`](../../../lib/docs.md), [`src/pages/showcase/docs`](../docs/docs.md).

Used by: [`src/app/routes`](../../../app/routes/docs.md).

Part of [`src/pages/showcase`](../docs.md).
