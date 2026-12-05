# `src/pages/MailPage` — MailPage

`/mail` — a mailbox (§14–§16, §20).

## Files

| File | What it is |
| --- | --- |
| `folders.ts` | The address keys that are places rather than adjustments (§history). |
| `index.tsx` | `/mail` — a mailbox (§14–§16, §20). |
| `MailList.tsx` | The list: search, bulk actions over the ticked threads, the threads, the pager. |
| `ReadingPane.tsx` | The open thread: its messages, and replying, filing and binning it. |
| `useMailPage.tsx` | The mailbox's state: folder, label, page and open thread in the address; the list and the open thread; and every action on them — star, file, bin, discard — plus the palette commands. |

## Entry points and exports

- `index.tsx` — the folder's import: `default (MailPage)`
- `folders.ts` — `PLACES`, `FOLDERS`, `asFolder`
- `MailList.tsx` — `MailList`
- `ReadingPane.tsx` — `ReadingPane`
- `useMailPage.tsx` — `useMailPage`

## Neighbours

Uses: [`src/api`](../../api/docs.md), [`src/commands`](../../commands/docs.md), [`src/components`](../../components/docs.md), [`src/components/mail`](../../components/mail/docs.md), [`src/components/mail/Composer`](../../components/mail/Composer/docs.md), [`src/hooks`](../../hooks/docs.md), [`src/lib`](../../lib/docs.md), [`src/settings`](../../settings/docs.md).

Used by: [`src/app/routes`](../../app/routes/docs.md).

Part of [`src/pages`](../docs.md).
