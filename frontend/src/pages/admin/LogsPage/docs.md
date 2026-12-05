# `src/pages/admin/LogsPage` — LogsPage

`/admin/logs` — what the platform has been doing, and why (§22).

## Files

| File | What it is |
| --- | --- |
| `index.tsx` | `/admin/logs` — what the platform has been doing, and why (§22). |
| `LevelStrip.tsx` | A severity floor, not a set of toggles: each chip is "this level and worse". |
| `LineDetail.tsx` | One line in full. |
| `LogActions.tsx` | Live/pause, refresh, and applying the retention policy. |
| `logColumns.tsx` | The same line as a card on a phone. |
| `logFormat.ts` | How often the tail asks, while it is running. |
| `useLogsPage.ts` | The log's question in the address, its reads, the tail and retention. |
| `useLogTail.ts` | Following the log: a poll every few seconds from a cursor, newest first. |

## Entry points and exports

- `index.tsx` — the folder's import: `paceOf`, `toneFor`, `default (LogsPage)`
- `LevelStrip.tsx` — `LevelStrip`
- `LineDetail.tsx` — `LineDetail`
- `LogActions.tsx` — `LogActions`
- `logColumns.tsx` — `logColumns`, `logCard`
- `logFormat.ts` — `POLL_MS`, `toneFor`, `paceOf`
- `useLogsPage.ts` — `useLogsPage`
- `useLogTail.ts` — `useLogTail`

## Neighbours

Uses: [`src/api`](../../../api/docs.md), [`src/app`](../../../app/docs.md), [`src/auth`](../../../auth/docs.md), [`src/commands`](../../../commands/docs.md), [`src/components`](../../../components/docs.md), [`src/components/listing`](../../../components/listing/docs.md), [`src/hooks`](../../../hooks/docs.md), [`src/lib`](../../../lib/docs.md), [`src/settings`](../../../settings/docs.md).

Used by: [`src/app/routes`](../../../app/routes/docs.md).

Part of [`src/pages/admin`](../docs.md).
