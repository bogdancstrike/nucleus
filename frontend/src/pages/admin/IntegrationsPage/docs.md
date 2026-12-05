# `src/pages/admin/IntegrationsPage` — IntegrationsPage

`/admin/integrations` — what this platform talks to (§26).

## Files

| File | What it is |
| --- | --- |
| `index.tsx` | `/admin/integrations` — what this platform talks to (§26). |
| `integrationColumns.tsx` | The integrations table's columns; the switch writes through `toggle`. |
| `integrationCopy.ts` | The tone a state earns. |
| `IntegrationFilters.tsx` | The category filter, and every state counted beside it. |
| `IntegrationPanel.tsx` | One integration: what it needs, what it has, and what a check established. |
| `useIntegrationsPage.ts` | The integrations, the open one, and switching, checking and configuring it. |

## Entry points and exports

- `index.tsx` — the folder's import: `situation`, `stateTone`, `default (IntegrationsPage)`
- `integrationColumns.tsx` — `integrationColumns`
- `integrationCopy.ts` — `stateTone`, `situation`, `byAttention`
- `IntegrationFilters.tsx` — `IntegrationFilters`
- `IntegrationPanel.tsx` — `IntegrationPanel`
- `useIntegrationsPage.ts` — `useIntegrationsPage`

## Neighbours

Uses: [`src/api`](../../../api/docs.md), [`src/app`](../../../app/docs.md), [`src/commands`](../../../commands/docs.md), [`src/components`](../../../components/docs.md), [`src/components/listing`](../../../components/listing/docs.md), [`src/hooks`](../../../hooks/docs.md), [`src/lib`](../../../lib/docs.md).

Used by: [`src/app/routes`](../../../app/routes/docs.md).

Part of [`src/pages/admin`](../docs.md).
