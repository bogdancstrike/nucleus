# `src/pages/AnnouncementsPage/parts` — Announcements page sections

The announcements page's sections: header, the reader's noticeboard, a notice, and the author's table.

## Files

| File | What it is |
| --- | --- |
| `AnnouncementsHeader.tsx` | The title, the reader/author switch and the write action. |
| `AuthoringTable.tsx` | The author's view: every notice whatever its state, and how far it got. |
| `Notice.tsx` | One notice, as prose. |
| `ReadView.tsx` | The reader's noticeboard: the category strip, the notices, and the history switch. |

## Entry points and exports

- `AnnouncementsHeader.tsx` — `AnnouncementsHeader`
- `AuthoringTable.tsx` — `AuthoringTable`
- `Notice.tsx` — `Notice`
- `ReadView.tsx` — `ReadView`

## Neighbours

Uses: [`src/api`](../../../api/docs.md), [`src/components`](../../../components/docs.md), [`src/lib`](../../../lib/docs.md), [`src/pages/AnnouncementsPage`](../docs.md).

Used by: [`src/pages/AnnouncementsPage`](../docs.md).

Part of [`src/pages/AnnouncementsPage`](../docs.md).
