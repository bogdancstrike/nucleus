# `src/pages/AuditExplorerPage` — AuditExplorerPage

The audit explorer (§21).

## Files

| File | What it is |
| --- | --- |
| `auditColumns.tsx` | When, who (and through whom), what, to what, how much changed, and how it ended. |
| `AuditFilters.tsx` | Search, action, result, resource type, dates and impersonation — every filter in the address. |
| `EntryDrawer.tsx` | One entry in full: who, what, to what, from where, and exactly what changed. |
| `index.tsx` | The audit explorer (§21). |
| `useAuditPage.ts` | The ledger's filters, sort and page in the address, the open entry, and the reads. |

## Entry points and exports

- `index.tsx` — the folder's import: `default (AuditExplorerPage)`
- `auditColumns.tsx` — `auditColumns`, `auditCard`
- `AuditFilters.tsx` — `AuditFilters`
- `EntryDrawer.tsx` — `EntryDrawer`
- `useAuditPage.ts` — `useAuditPage`

## Neighbours

Uses: [`src/api`](../../api/docs.md), [`src/commands`](../../commands/docs.md), [`src/components`](../../components/docs.md), [`src/components/audit`](../../components/audit/docs.md), [`src/components/feedback`](../../components/feedback/docs.md), [`src/components/listing`](../../components/listing/docs.md), [`src/hooks`](../../hooks/docs.md), [`src/lib`](../../lib/docs.md).

Used by: [`src/app/routes`](../../app/routes/docs.md).

Part of [`src/pages`](../docs.md).
