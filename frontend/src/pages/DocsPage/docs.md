# `src/pages/DocsPage` — DocsPage

`/docs` and `/docs/<page>` — the wiki (§48–49).

## Files

| File | What it is |
| --- | --- |
| `DocsHome.tsx` | The spaces are still being read: their tiles' places are held. |
| `DocsRail.tsx` | The space picker, search, the page tree and New page. |
| `index.tsx` | `/docs` and `/docs/<page>` — the wiki (§48–49). |
| `NewSpaceModal.tsx` | Exports `NewSpaceModal`. |
| `useDocsPage.tsx` | The wiki's state: the open page and space, the tree, recent pages and search results, moving a page, and the palette commands. |

## Entry points and exports

- `index.tsx` — the folder's import: `default (DocsPage)`
- `DocsHome.tsx` — `DocsHome`
- `DocsRail.tsx` — `DocsRail`
- `NewSpaceModal.tsx` — `NewSpaceModal`
- `useDocsPage.tsx` — `useDocsPage`

## Neighbours

Uses: [`src/api/docs`](../../api/docs/docs.md), [`src/commands`](../../commands/docs.md), [`src/components`](../../components/docs.md), [`src/components/docs`](../../components/docs/docs.md), [`src/components/docs/DocView`](../../components/docs/DocView/docs.md), [`src/hooks`](../../hooks/docs.md), [`src/lib`](../../lib/docs.md), [`src/styles`](../../styles/docs.md).

Used by: [`src/app/routes`](../../app/routes/docs.md).

Part of [`src/pages`](../docs.md).
