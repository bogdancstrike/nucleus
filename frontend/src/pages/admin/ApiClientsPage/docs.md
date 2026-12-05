# `src/pages/admin/ApiClientsPage` — ApiClientsPage

`/admin/api` — the machines that call this platform (§25).

## Files

| File | What it is |
| --- | --- |
| `clientColumns.tsx` | The same row as a card on a phone. |
| `ClientDetail.tsx` | One client: its keys, its limits, and the requests it has recently made. |
| `ClientDrawer.tsx` | One client in the drawer the address opens, with its retirement. |
| `ClientKeys.tsx` | A client's keys, each with its state in words and its rotate and revoke. |
| `credentialCopy.ts` | The tone a credential's state earns. |
| `index.tsx` | `/admin/api` — the machines that call this platform (§25). |
| `NewClientModal.tsx` | Register a client; its first key is minted with it and shown once. |
| `SecretModal.tsx` | The one place a secret is ever shown. |
| `useApiClientsPage.ts` | The clients, the open one, and the key operations on it. |

## Entry points and exports

- `index.tsx` — the folder's import: `credentialStory`, `stateTone`, `default (ApiClientsPage)`
- `clientColumns.tsx` — `clientColumns`, `clientCard`
- `ClientDetail.tsx` — `ClientDetail`
- `ClientDrawer.tsx` — `ClientDrawer`
- `ClientKeys.tsx` — `ClientKeys`
- `credentialCopy.ts` — `stateTone`, `credentialStory`
- `NewClientModal.tsx` — `NewClientModal`
- `SecretModal.tsx` — `SecretModal`
- `useApiClientsPage.ts` — `useApiClientsPage`

## Neighbours

Uses: [`src/api`](../../../api/docs.md), [`src/app`](../../../app/docs.md), [`src/commands`](../../../commands/docs.md), [`src/components`](../../../components/docs.md), [`src/components/listing`](../../../components/listing/docs.md), [`src/hooks`](../../../hooks/docs.md), [`src/lib`](../../../lib/docs.md).

Used by: [`src/app/routes`](../../../app/routes/docs.md).

Part of [`src/pages/admin`](../docs.md).
