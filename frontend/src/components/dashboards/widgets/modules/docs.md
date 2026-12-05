# `src/components/dashboards/widgets/modules` — modules

The widgets that are *pages of this product*, drawn small (§45).

## Files

| File | What it is |
| --- | --- |
| `AnnouncementsBody.tsx` | What has been announced, pinned first — the order the page itself uses. |
| `CalendarBody.tsx` | What is coming up, grouped by the day it lands on. |
| `ExplorerBody.tsx` | The questions this reader saved, ready to be asked again. |
| `FavoritesBody.tsx` | The places this reader keeps coming back to. |
| `FilesBody.tsx` | What has been uploaded lately, largest facts first: name, size, when. |
| `index.ts` | The widgets that are *pages of this product*, drawn small (§45). |
| `MailBody.tsx` | What is waiting in the inbox. |
| `NotificationsBody.tsx` | What the platform has told this reader, newest first. |
| `ProjectsBody.tsx` | Delivery, project by project. |
| `RelationshipsBody.tsx` | The records everything else hangs off. |
| `shared.tsx` | What every module widget body shares: its props, its loading and empty states, and the link to its page. |
| `TasksBody.tsx` | Work in flight — either one kanban board's lanes, or the task dataset. |

## Entry points and exports

- `index.ts` — the folder's import: `TasksBody`, `ProjectsBody`, `MailBody`, `FilesBody`, `NotificationsBody`, `AnnouncementsBody`, `ExplorerBody`, `RelationshipsBody`, `FavoritesBody`, `CalendarBody`
- `AnnouncementsBody.tsx` — `AnnouncementsBody`
- `CalendarBody.tsx` — `CalendarBody`
- `ExplorerBody.tsx` — `ExplorerBody`
- `FavoritesBody.tsx` — `FavoritesBody`
- `FilesBody.tsx` — `FilesBody`
- `MailBody.tsx` — `MailBody`
- `NotificationsBody.tsx` — `NotificationsBody`
- `ProjectsBody.tsx` — `ProjectsBody`
- `RelationshipsBody.tsx` — `RelationshipsBody`
- `shared.tsx` — `ROWS`, `Loading`, `Nothing`, `MoreLink`
- `TasksBody.tsx` — `TasksBody`

## Neighbours

Uses: [`src/api`](../../../../api/docs.md), [`src/components`](../../../docs.md), [`src/lib`](../../../../lib/docs.md), [`src/theme`](../../../../theme/docs.md).

Used by: [`src/components/dashboards/widgets`](../docs.md).

Part of [`src/components/dashboards/widgets`](../docs.md).
