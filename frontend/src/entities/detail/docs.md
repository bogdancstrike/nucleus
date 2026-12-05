# `src/entities/detail` — detail

Pieces every record's own page shares; the layout stays with each page.

## Files

| File | What it is |
| --- | --- |
| `Field.tsx` | A labelled control in a record page's side panel. |
| `index.ts` | Pieces every record's own page shares; the layout stays with each page. |
| `RecordButtons.tsx` | The Edit and Delete buttons on a record's own page (§7, §76). |
| `RecordFields.tsx` | The two controls a record page's side panel is mostly made of: a declared choice written as soon as it is picked, and a person. |

## Entry points and exports

- `index.ts` — the folder's import: `Field`, `RecordDeleteButton`, `RecordEditButton`, `ChoiceField`, `PersonField`
- `Field.tsx` — `Field`
- `RecordButtons.tsx` — `RecordEditButton`, `RecordDeleteButton`
- `RecordFields.tsx` — `ChoiceField`, `PersonField`

## Neighbours

Uses: [`src/components`](../../components/docs.md), [`src/components/records`](../../components/records/docs.md), [`src/lib`](../../lib/docs.md).

Used by: [`src/components/kanban/CardDrawer`](../../components/kanban/CardDrawer/docs.md), [`src/pages/EntityDetailPage`](../../pages/EntityDetailPage/docs.md), [`src/pages/entities/ProjectDeliveryPage`](../../pages/entities/ProjectDeliveryPage/docs.md), [`src/pages/entities/TaskDetailPage`](../../pages/entities/TaskDetailPage/docs.md), [`src/pages/entities/TicketConsolePage`](../../pages/entities/TicketConsolePage/docs.md).

Part of [`src/entities`](../docs.md).
