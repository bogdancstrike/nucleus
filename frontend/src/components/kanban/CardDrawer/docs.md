# `src/components/kanban/CardDrawer` — CardDrawer

A card, opened (§18, §36).

## Files

| File | What it is |
| --- | --- |
| `CardChecklist.tsx` | A checklist is a field on the card, audited with every other edit — a "checklist API" would be a second set of rules about who may tick a box. |
| `CardFields.tsx` | Lane, priority, assignee, points, parent and labels — each written as soon as it changes. |
| `index.tsx` | A card, opened (§18, §36). |
| `useCardDrawer.ts` | The card behind the drawer, and every write the drawer makes to it. |

## Entry points and exports

- `index.tsx` — the folder's import: `CardDrawer`
- `CardChecklist.tsx` — `CardChecklist`
- `CardFields.tsx` — `CardFields`
- `useCardDrawer.ts` — `useCardDrawer`

## Neighbours

Uses: [`src/api`](../../../api/docs.md), [`src/app`](../../../app/docs.md), [`src/components`](../../docs.md), [`src/components/audit`](../../audit/docs.md), [`src/components/comments`](../../comments/docs.md), [`src/components/kanban`](../docs.md), [`src/entities/detail`](../../../entities/detail/docs.md), [`src/lib`](../../../lib/docs.md).

Used by: [`src/pages/KanbanPage`](../../../pages/KanbanPage/docs.md).

Part of [`src/components/kanban`](../docs.md).
