# `src/pages/DocumentsPage` — /ai/documents — ask your documents

Collections of documents to ask (§44): `useDocumentsPage` reads and derives, `model.tsx` holds helpers, `parts/` the collection picker and detail.

## Files

| File | What it is |
| --- | --- |
| `index.tsx` | Default export `DocumentsPage`. |
| `model.tsx` | The knowledge page's helpers |
| `useCollectionAddress.ts` | Where the documents page is, kept in the address so Back and a pasted link both land in the same place: which collection (none means the library overview), which tab (its documents by default, or asking it), which… |
| `useDocumentsPage.tsx` | What the page reads, what it keeps in the address, and what it derives |

## Folders

- [`src/pages/DocumentsPage/parts`](parts/docs.md) — Documents page sections

## Entry points and exports

- `index.tsx` — the folder's import: `default (DocumentsPage)`
- `model.tsx` — `SCOPE_LABEL`
- `useCollectionAddress.ts` — `useCollectionAddress`
- `useDocumentsPage.tsx` — `useDocumentsPage`

## Neighbours

Uses: [`src/api`](../../api/docs.md), [`src/auth`](../../auth/docs.md), [`src/commands`](../../commands/docs.md), [`src/components`](../../components/docs.md), [`src/components/files`](../../components/files/docs.md), [`src/components/knowledge`](../../components/knowledge/docs.md), [`src/hooks`](../../hooks/docs.md), [`src/lib`](../../lib/docs.md), [`src/styles`](../../styles/docs.md).

Used by: [`src/app/routes`](../../app/routes/docs.md).

Part of [`src/pages`](../docs.md).
