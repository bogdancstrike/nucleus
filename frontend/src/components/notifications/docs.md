# `src/components/notifications` — Notifications

The header bell, the notification centre's digest, and how a notification is drawn (§17).

## Files

| File | What it is |
| --- | --- |
| `NotificationBell.tsx` | The header bell (§17): the count always, the newest few on demand. |
| `NotificationDigest.tsx` | The four questions somebody opens the notification centre with (§17). |
| `presentation.tsx` | How a notification is drawn, decided in one place. |

## Tests

`NotificationBell.test.tsx`.

## Entry points and exports

- `NotificationBell.tsx` — `NotificationBell`
- `NotificationDigest.tsx` — `NotificationDigest`
- `presentation.tsx` — `categoryIcon`, `severityColor`, `humanise`

## Neighbours

Uses: [`src/api`](../../api/docs.md), [`src/components`](../docs.md), [`src/hooks`](../../hooks/docs.md), [`src/lib`](../../lib/docs.md), [`src/live`](../../live/docs.md), [`src/theme`](../../theme/docs.md).

Used by: [`src/app/shell`](../../app/shell/docs.md), [`src/pages/NotificationsPage`](../../pages/NotificationsPage/docs.md), [`src/pages/NotificationsPage/parts`](../../pages/NotificationsPage/parts/docs.md).

Part of [`src/components`](../docs.md).
