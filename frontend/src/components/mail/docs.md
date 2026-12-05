# `src/components/mail` — Mail

The mailbox (§14–16): folder rail, thread list, thread reader, and the composer in `Composer/`.

## Files

| File | What it is |
| --- | --- |
| `FolderRail.tsx` | The mailbox's folders and labels (§14, §20). |
| `ThreadList.tsx` | The list of conversations (§14, §20). |
| `ThreadReader.tsx` | One conversation, read (§15). |

## Folders

- [`src/components/mail/Composer`](Composer/docs.md) — Composer

## Entry points and exports

- `FolderRail.tsx` — `FOLDER_META`, `FolderRail`
- `ThreadList.tsx` — `withWhom`, `ThreadList`
- `ThreadReader.tsx` — `ThreadReader`

## Neighbours

Uses: [`src/api`](../../api/docs.md), [`src/components`](../docs.md), [`src/lib`](../../lib/docs.md).

Used by: [`src/pages/MailPage`](../../pages/MailPage/docs.md).

Part of [`src/components`](../docs.md).
