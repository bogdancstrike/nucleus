# `src/components/announcements` — Announcements

The platform's notices: the banner the shell shows, and the editor (fields and value mapping) administrators write them with (§17).

## Files

| File | What it is |
| --- | --- |
| `AnnouncementBanner.tsx` | The platform's own voice, in the shell (§17). |
| `AnnouncementEditor.tsx` | Writing a notice (§10, §17). |
| `AnnouncementFields.tsx` | The editor's fields, in the order somebody writes a notice. |
| `editorValues.ts` | The announcement editor's vocabulary and values: what the form offers, how it starts, what it sends. |

## Tests

`AnnouncementBanner.test.tsx`, `AnnouncementEditor.test.ts`.

## Entry points and exports

- `AnnouncementBanner.tsx` — `interrupts`, `ranked`, `AnnouncementBanner`
- `AnnouncementEditor.tsx` — `AnnouncementEditor`
- `AnnouncementFields.tsx` — `AnnouncementFields`
- `editorValues.ts` — `CATEGORIES`, `ROLES`, `windowProblem`, `seedValues`, `toInput`

## Neighbours

Uses: [`src/api`](../../api/docs.md), [`src/auth`](../../auth/docs.md), [`src/hooks`](../../hooks/docs.md), [`src/lib`](../../lib/docs.md).

Used by: [`src/app`](../../app/docs.md), [`src/pages/AnnouncementsPage`](../../pages/AnnouncementsPage/docs.md).

Part of [`src/components`](../docs.md).
