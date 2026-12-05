# `src/components/mail/Composer` — Composer

Writing a message (§16).

## Files

| File | What it is |
| --- | --- |
| `compose.ts` | Which placeholders a body still carries. |
| `index.tsx` | Writing a message (§16). |
| `useComposerActions.ts` | The composer's behaviour: reset on every open (new, reply or draft), fill from a template on the server, and save — as a draft, or sent to the Outbox. |

## Entry points and exports

- `index.tsx` — the folder's import: `replyDefaults`, `unfilledPlaceholders`, `Composer`
- `compose.ts` — `unfilledPlaceholders`, `replyDefaults`
- `useComposerActions.ts` — `useComposerActions`

## Neighbours

Uses: [`src/api`](../../../api/docs.md), [`src/hooks`](../../../hooks/docs.md), [`src/lib`](../../../lib/docs.md).

Used by: [`src/pages/MailPage`](../../../pages/MailPage/docs.md).

Part of [`src/components/mail`](../docs.md).
