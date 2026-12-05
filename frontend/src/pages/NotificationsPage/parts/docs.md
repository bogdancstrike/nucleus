# `src/pages/NotificationsPage/parts` — Notification centre sections

The header with bulk actions, the filters and the list.

## Files

| File | What it is |
| --- | --- |
| `NotificationFilters.tsx` | Read state, category, severity, grouping and search. |
| `NotificationList.tsx` | The notifications themselves, or why there are none, with paging. |
| `NotificationsHeader.tsx` | The title, the unread count and the bulk actions. |

## Entry points and exports

- `NotificationFilters.tsx` — `NotificationFilters`
- `NotificationList.tsx` — `NotificationList`
- `NotificationsHeader.tsx` — `NotificationsHeader`

## Neighbours

Uses: [`src/components`](../../../components/docs.md), [`src/components/notifications`](../../../components/notifications/docs.md), [`src/lib`](../../../lib/docs.md), [`src/pages/NotificationsPage`](../docs.md).

Used by: [`src/pages/NotificationsPage`](../docs.md), [`src/pages/OnboardingPage/previews`](../../OnboardingPage/previews/docs.md).

Part of [`src/pages/NotificationsPage`](../docs.md).
