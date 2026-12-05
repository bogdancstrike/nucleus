# `src/pages/FilesPage` — FilesPage

`/files` — the file manager (§20).

## Files

| File | What it is |
| --- | --- |
| `BulkBar.tsx` | What can be done to the ticked files at once: download, move, delete. |
| `DropArea.tsx` | The file list, which is also where files are dropped. |
| `FileTable.tsx` | The open folder's files: preview, download, rename, move and delete, ticked for bulk. |
| `FolderRail.tsx` | The folders as a tree, with what the store holds and the folder actions. |
| `FolderTools.tsx` | Search the open folder, and the folder's own menu — delete, only when it is empty. |
| `index.tsx` | `/files` — the file manager (§20). |
| `MoveModal.tsx` | Move the ticked files to another folder. |
| `RenameModal.tsx` | Rename and move, in one dialog. |
| `transfers.ts` | Where the reader is in the tree. |
| `TransferTray.tsx` | The uploads in flight and just finished, with their progress. |
| `useFilesPage.tsx` | The file store's state: the open folder and previewed file in the address, the tree and the folder's files, uploads in flight, the tick-box selection, and every write — upload, download, rename, move, delete, folders. |
| `useFileWrites.ts` | Every write to the store: download, rename, move, delete — one or many — and folders. |
| `useFolderTree.tsx` | The folder tree as the rail draws it — each label a drop target for ticked files — and what the store holds, the open folder, and why it cannot be deleted when it cannot. |

## Entry points and exports

- `index.tsx` — the folder's import: `default (FilesPage)`
- `BulkBar.tsx` — `BulkBar`
- `DropArea.tsx` — `DropArea`
- `FileTable.tsx` — `FileTable`
- `FolderRail.tsx` — `FolderRail`
- `FolderTools.tsx` — `FolderTools`
- `MoveModal.tsx` — `MoveModal`
- `RenameModal.tsx` — `RenameModal`
- `transfers.ts` — `UNFILED`
- `TransferTray.tsx` — `TransferTray`
- `useFilesPage.tsx` — `useFilesPage`
- `useFileWrites.ts` — `useFileWrites`
- `useFolderTree.tsx` — `useFolderTree`

## Neighbours

Uses: [`src/api`](../../api/docs.md), [`src/commands`](../../commands/docs.md), [`src/components`](../../components/docs.md), [`src/components/feedback`](../../components/feedback/docs.md), [`src/components/files`](../../components/files/docs.md), [`src/hooks`](../../hooks/docs.md), [`src/lib`](../../lib/docs.md).

Used by: [`src/app/routes`](../../app/routes/docs.md), [`src/pages/OnboardingPage/previews`](../OnboardingPage/previews/docs.md).

Part of [`src/pages`](../docs.md).
