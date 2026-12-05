# `src/pages/NotificationsPage` — /notifications — the notification centre

Everything addressed to the reader (§17): `useNotificationsPage` reads and keeps filters in the address, `model.tsx` holds the vocabulary, `parts/` the sections.

## Files

| File | What it is |
| --- | --- |
| `index.tsx` | Default export `NotificationsPage`. |
| `model.tsx` | The notification centre's vocabulary: read states, severity colours, and the read-state helper. |
| `useNotificationsPage.tsx` | What the page reads, what it keeps in the address, and what it derives. |

## Folders

- [`src/pages/NotificationsPage/parts`](parts/docs.md) — Notification centre sections

## Entry points and exports

- `index.tsx` — the folder's import: `default (NotificationsPage)`
- `model.tsx` — `severityTag`, `READ_STATES`, `withReadState`
- `useNotificationsPage.tsx` — `useNotificationsPage`

## Neighbours

Uses: [`src/api`](../../api/docs.md), [`src/commands`](../../commands/docs.md), [`src/components/notifications`](../../components/notifications/docs.md), [`src/hooks`](../../hooks/docs.md), [`src/lib`](../../lib/docs.md), [`src/live`](../../live/docs.md).

Used by: [`src/app/routes`](../../app/routes/docs.md), [`src/pages/OnboardingPage/previews`](../OnboardingPage/previews/docs.md).

Part of [`src/pages`](../docs.md).
