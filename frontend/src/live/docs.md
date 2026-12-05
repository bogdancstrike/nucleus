# `src/live` — The live channel

One WebSocket for the whole app (§17): `LiveProvider` delivers events, notifications pop up by the reader's settings, and presence follows activity.

## Files

| File | What it is |
| --- | --- |
| `liveContext.ts` | The live channel's shared shape: its status, its messages, the context the provider fills, and the reconnect timings |
| `LiveProvider.tsx` | The live channel (§17): one WebSocket for the whole application |
| `popups.ts` | How an arriving notification reaches the screen: the reader's pop-up settings, and the cap on toasts |
| `presence.ts` | Presence (§47): away when the tab is hidden or nobody has touched it for a while, online again at the next sign of life |
| `socket.ts` | The live channel's address, on whichever origin served the app |
| `useLive.ts` | Reading the live channel from a component: its state, its events, and whether to poll instead |

## Tests

`LiveEvents.test.tsx`, `LiveProvider.backsOffServer.test.tsx`, `LiveProvider.test.tsx`.

## Entry points and exports

- `liveContext.ts` — `LiveContext`, `BACKOFF`, `SILENCE_LIMIT_MS`
- `LiveProvider.tsx` — `LiveProvider`, `useLive`, `useLiveEvents`, `usePollInterval`
- `popups.ts` — `popUp`
- `presence.ts` — `createPresence`
- `socket.ts` — `socketUrl`, `isRefusal`
- `useLive.ts` — `useLive`, `useLiveEvents`, `usePollInterval`

## Neighbours

Uses: [`src`](../docs.md), [`src/api`](../api/docs.md), [`src/lib`](../lib/docs.md), [`src/settings`](../settings/docs.md).

Used by: [`src`](../docs.md), [`src/app/shell`](../app/shell/docs.md), [`src/components/collab`](../components/collab/docs.md), [`src/components/notifications`](../components/notifications/docs.md), [`src/pages/ChatPage`](../pages/ChatPage/docs.md), [`src/pages/NotificationsPage`](../pages/NotificationsPage/docs.md), [`src/settings`](../settings/docs.md), [`src/test`](../test/docs.md).

Part of [`src`](../docs.md).
