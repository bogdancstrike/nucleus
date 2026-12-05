# `src/components/collab` — Collaboration

Chat and record conversations (§47): the channel rail, conversation view, composer, message item and dialogs (subfolders), plus presence dots, Markdown-lite, typing/seen furniture and record backlinks.

## Files

| File | What it is |
| --- | --- |
| `ConversationBits.tsx` | The small furniture of a conversation (§47): who has seen it, who is typing, where a day begins, and where the unread part starts. |
| `MarkdownLite.tsx` | Markdown-lite (§47): what people actually type in a chat box, and no more. |
| `presence.tsx` | Live presence (§47): the green and amber dots. |
| `RecordBacklinks.tsx` | "Pages about this record" (§48): the wiki pages that link here, above the record's conversation. |
| `useConversation.ts` | One conversation — a channel's or a record's — as the page sees it (§36, §47). |

## Folders

- [`src/components/collab/ChannelRail`](ChannelRail/docs.md) — ChannelRail
- [`src/components/collab/ChatDialogs`](ChatDialogs/docs.md) — ChatDialogs
- [`src/components/collab/Composer`](Composer/docs.md) — Composer
- [`src/components/collab/ConversationView`](ConversationView/docs.md) — ConversationView
- [`src/components/collab/MessageItem`](MessageItem/docs.md) — MessageItem

## Tests

`collab.test.tsx`.

## Entry points and exports

- `ConversationBits.tsx` — `SeenBy`, `typingText`, `TypingLine`, `dayLabel`, `DayDivider`, `NewDivider`
- `MarkdownLite.tsx` — `renderInline`, `chunks`, `MarkdownLite`
- `presence.tsx` — `usePresence`, `PresenceDot`
- `RecordBacklinks.tsx` — `RecordBacklinks`
- `useConversation.ts` — `conversationKey`, `useConversation`

## Neighbours

Uses: [`src/api`](../../api/docs.md), [`src/api/docs`](../../api/docs/docs.md), [`src/components`](../docs.md), [`src/lib`](../../lib/docs.md), [`src/live`](../../live/docs.md), [`src/settings`](../../settings/docs.md).

Used by: [`src/components/comments`](../comments/docs.md), [`src/components/docs/BlockView`](../docs/BlockView/docs.md), [`src/components/docs/DocView`](../docs/DocView/docs.md), [`src/pages/ChatPage`](../../pages/ChatPage/docs.md).

Part of [`src/components`](../docs.md).
