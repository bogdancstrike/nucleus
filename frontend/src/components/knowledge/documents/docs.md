# `src/components/knowledge/documents` — A collection's documents

Uploading and managing a collection's files: the drop zone, upload tray, document row, actions and upload limits.

## Files

| File | What it is |
| --- | --- |
| `DocumentRow.tsx` | The reading's stages, in order, as a reader names them. |
| `DropZone.tsx` | Where files are dropped — larger, and saying what it is for, while the collection is empty. |
| `uploads.ts` | The converter's own ceiling; the server refuses above it too. |
| `UploadTray.tsx` | Each file on its way in: its progress, then what happened, with cancel, retry and dismiss. |
| `useDocumentActions.ts` | What can be done to a document already in the collection: read it again, remove it, rename its file. |

## Entry points and exports

- `DocumentRow.tsx` — `DocumentRow`
- `DropZone.tsx` — `DropZone`
- `uploads.ts` — `DEFAULT_MAX_BYTES`, `refusal`, `extensionOf`, `useRefreshCollection`, `useUploadTray`
- `UploadTray.tsx` — `UploadTray`
- `useDocumentActions.ts` — `useDocumentActions`

## Neighbours

Uses: [`src/api`](../../../api/docs.md), [`src/components`](../../docs.md), [`src/lib`](../../../lib/docs.md).

Used by: [`src/components/knowledge`](../docs.md).

Part of [`src/components/knowledge`](../docs.md).
