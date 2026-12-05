# `src/pages/ChatPage` — ChatPage

`/chat` — team chat (§47).

## Files

| File | What it is |
| --- | --- |
| `ChannelHeader.tsx` | Exports `ChannelHeader`. |
| `ChatPane.tsx` | The open conversation — or why it cannot be shown, or the invitation to pick one. |
| `index.tsx` | `/chat` — team chat (§47). |
| `ThreadPanel.tsx` | Exports `ThreadPanel`. |
| `useChatPage.tsx` | Chat's state: the channel in the address and its thread overlay, the channel list and the open channel kept live, the search, and joining, leaving and muting. |

## Entry points and exports

- `index.tsx` — the folder's import: `default (ChatPage)`
- `ChannelHeader.tsx` — `ChannelHeader`
- `ChatPane.tsx` — `ChatPane`
- `ThreadPanel.tsx` — `ThreadPanel`
- `useChatPage.tsx` — `useChatPage`

## Neighbours

Uses: [`src/api`](../../api/docs.md), [`src/app`](../../app/docs.md), [`src/commands`](../../commands/docs.md), [`src/components`](../../components/docs.md), [`src/components/collab`](../../components/collab/docs.md), [`src/components/collab/ChannelRail`](../../components/collab/ChannelRail/docs.md), [`src/components/collab/ChatDialogs`](../../components/collab/ChatDialogs/docs.md), [`src/components/collab/ConversationView`](../../components/collab/ConversationView/docs.md), [`src/components/collab/MessageItem`](../../components/collab/MessageItem/docs.md), [`src/hooks`](../../hooks/docs.md), [`src/lib`](../../lib/docs.md), [`src/live`](../../live/docs.md), [`src/styles`](../../styles/docs.md).

Used by: [`src/app/routes`](../../app/routes/docs.md).

Part of [`src/pages`](../docs.md).
