# `src/components/docs/DocView` — DocView

One wiki page, read or edited (§48–49).

## Files

| File | What it is |
| --- | --- |
| `AddBlock.tsx` | Exports `AddBlock`. |
| `DocBody.tsx` | The blocks — drawn, or each with its editor and its rail while editing. |
| `DocSide.tsx` | The side column: the meeting it notes, its action items, its links and the page facts. |
| `DocToolbar.tsx` | Where the page sits, whether it is saved, and edit, history, summarise and delete. |
| `index.tsx` | One wiki page, read or edited (§48–49). |
| `useDocView.ts` | A wiki page's state: the page, the draft being edited (saved a moment after the last change, refused if somebody else saved first), linking, summarising, turning action items into tasks, and deleting the page. |

## Entry points and exports

- `index.tsx` — the folder's import: `DocView`
- `AddBlock.tsx` — `AddBlock`
- `DocBody.tsx` — `DocBody`
- `DocSide.tsx` — `DocSide`
- `DocToolbar.tsx` — `DocToolbar`
- `useDocView.ts` — `useDocView`

## Neighbours

Uses: [`src/api`](../../../api/docs.md), [`src/api/docs`](../../../api/docs/docs.md), [`src/components`](../../docs.md), [`src/components/collab`](../../collab/docs.md), [`src/components/collab/MessageItem`](../../collab/MessageItem/docs.md), [`src/components/docs`](../docs.md), [`src/components/docs/BlockEditor`](../BlockEditor/docs.md), [`src/components/docs/BlockView`](../BlockView/docs.md), [`src/hooks`](../../../hooks/docs.md), [`src/lib`](../../../lib/docs.md), [`src/settings`](../../../settings/docs.md).

Used by: [`src/pages/DocsPage`](../../../pages/DocsPage/docs.md).

Part of [`src/components/docs`](../docs.md).
