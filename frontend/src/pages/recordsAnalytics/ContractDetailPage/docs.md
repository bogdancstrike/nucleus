# `src/pages/recordsAnalytics/ContractDetailPage` — ContractDetailPage

One contract (§13): its terms and dates, where it is in the renewal pipeline (each step a button that moves it), its customer's health, its documents, and its full history — versions that can be compared and restored like any record's (§17).

## Files

| File | What it is |
| --- | --- |
| `ContractFiles.tsx` | The contract's documents, and attaching one into the contract's own folder. |
| `ContractOverview.tsx` | The contract's terms, and what the customer's health means for this renewal. |
| `index.tsx` | One contract (§13): its terms and dates, where it is in the renewal pipeline (each step a button that moves it), its customer's health, its documents, and its full history — versions that can be compared and restored… |

## Entry points and exports

- `index.tsx` — the folder's import: `default (ContractDetailPage)`
- `ContractFiles.tsx` — `useContractFiles`, `ContractFiles`
- `ContractOverview.tsx` — `ContractOverview`

## Neighbours

Uses: [`src/api`](../../../api/docs.md), [`src/api/recordsAnalytics`](../../../api/recordsAnalytics/docs.md), [`src/app`](../../../app/docs.md), [`src/commands`](../../../commands/docs.md), [`src/components`](../../../components/docs.md), [`src/components/layout`](../../../components/layout/docs.md), [`src/components/recordsAnalytics`](../../../components/recordsAnalytics/docs.md), [`src/components/recordsAnalytics/ContractForm`](../../../components/recordsAnalytics/ContractForm/docs.md), [`src/components/recordsAnalytics/VersionHistory`](../../../components/recordsAnalytics/VersionHistory/docs.md), [`src/framework`](../../../framework/docs.md), [`src/hooks`](../../../hooks/docs.md), [`src/lib`](../../../lib/docs.md), [`src/pages/recordsAnalytics/ContractsPage`](../ContractsPage/docs.md), [`src/styles`](../../../styles/docs.md).

Used by: [`src/app/routes`](../../../app/routes/docs.md).

Part of [`src/pages/recordsAnalytics`](../docs.md).
