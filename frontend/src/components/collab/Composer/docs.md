# `src/components/collab/Composer` — Composer

The message box (§47): markdown-lite, @mentions from the directory, emoji, and files.

## Files

| File | What it is |
| --- | --- |
| `ComposerParts.tsx` | The files on their way with the message: progress, an error, or ready — each removable. |
| `index.tsx` | The message box (§47): markdown-lite, @mentions from the directory, emoji, and files. |
| `mentions.ts` | The directory matches anywhere in a name; a mention picker should offer the people whose name *starts* with what was typed first — "@Mar" is Mara before it is Adrian from Marketing. |
| `useAttachments.ts` | Files attached to the message being written: each uploaded straight away, with its progress or its error. |
| `useMentionSuggestions.ts` | The people an "@name" being typed could mean, best match first. |

## Entry points and exports

- `index.tsx` — the folder's import: `mentionAt`, `rankPeople`, `Composer`
- `ComposerParts.tsx` — `PendingFiles`, `MentionList`
- `mentions.ts` — `EMOJI`, `rankPeople`, `mentionAt`
- `useAttachments.ts` — `useAttachments`
- `useMentionSuggestions.ts` — `useMentionSuggestions`

## Neighbours

Uses: [`src/api`](../../../api/docs.md), [`src/components`](../../docs.md), [`src/hooks`](../../../hooks/docs.md), [`src/lib`](../../../lib/docs.md).

Used by: [`src/components/collab/ConversationView`](../ConversationView/docs.md), [`src/components/collab/MessageItem`](../MessageItem/docs.md), [`src/components/comments`](../../comments/docs.md).

Part of [`src/components/collab`](../docs.md).
