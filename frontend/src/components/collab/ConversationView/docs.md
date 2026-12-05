# `src/components/collab/ConversationView` — ConversationView

A conversation's messages, newest at the bottom (§47) — used for a channel and, with `parentId`, for the replies in a thread panel.

## Files

| File | What it is |
| --- | --- |
| `grouping.ts` | Lines this close together from one person read as one message. |
| `index.tsx` | A conversation's messages, newest at the bottom (§47) — used for a channel and, with `parentId`, for the replies in a thread panel. |
| `useConversationScroll.ts` | Stay at the bottom while the reader is at the bottom, keep their place when they have scrolled up, and bring a highlighted line (a search hit) into view. |

## Entry points and exports

- `index.tsx` — the folder's import: `sameDay`, `ConversationView`
- `grouping.ts` — `sameDay`, `continues`
- `useConversationScroll.ts` — `useConversationScroll`

## Neighbours

Uses: [`src/api`](../../../api/docs.md), [`src/auth`](../../../auth/docs.md), [`src/components`](../../docs.md), [`src/components/collab`](../docs.md), [`src/components/collab/Composer`](../Composer/docs.md), [`src/components/collab/MessageItem`](../MessageItem/docs.md).

Used by: [`src/pages/ChatPage`](../../../pages/ChatPage/docs.md).

Part of [`src/components/collab`](../docs.md).
