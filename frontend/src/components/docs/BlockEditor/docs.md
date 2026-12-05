# `src/components/docs/BlockEditor` — BlockEditor

A block's editor in the wiki page editor (§48): a registry from block kind to editor.

## Files

| File | What it is |
| --- | --- |
| `DataBlockSettings.tsx` | Exports `CHARTS`, `ChartSettings`, `ReportSettings`. |
| `dataEditors.tsx` | Editors for the blocks that point at something: images, charts, reports, records and actions. |
| `ImageSettings.tsx` | Exports `ImageSettings`. |
| `index.tsx` | A block's editor in the wiki page editor (§48): a registry from block kind to editor. |
| `registry.ts` | Which editor a block kind gets — one entry per kind, so adding a kind is adding a line here and a component, not a case in a growing switch. |
| `TableEditor.tsx` | Exports `TableEditor`. |
| `textEditors.tsx` | Editors for the blocks that are words: headings, prose, callouts, code, lists and checklists. |

## Entry points and exports

- `index.tsx` — the folder's import: `BlockEditor`
- `DataBlockSettings.tsx` — `CHARTS`, `ChartSettings`, `ReportSettings`
- `dataEditors.tsx` — `ImageBlockEditor`, `ChartBlockEditor`, `ReportBlockEditor`, `RecordBlockEditor`, `ActionEditor`
- `ImageSettings.tsx` — `ImageSettings`
- `TableEditor.tsx` — `TableEditor`
- `textEditors.tsx` — `HeadingEditor`, `ProseEditor`, `CalloutEditor`, `CodeEditor`, `ListEditor`, `ChecklistEditor`

## Neighbours

Uses: [`src/api`](../../../api/docs.md), [`src/api/docs`](../../../api/docs/docs.md), [`src/components`](../../docs.md), [`src/components/docs`](../docs.md), [`src/components/docs/BlockView`](../BlockView/docs.md), [`src/lib`](../../../lib/docs.md).

Used by: [`src/components/docs/DocView`](../DocView/docs.md).

Part of [`src/components/docs`](../docs.md).
