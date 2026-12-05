# `src/pages/DataExplorerPage` — Data Explorer is the canonical composition of platform query primitives

Data Explorer is the canonical composition of platform query primitives. Its entire state is URL-backed, so back/forward, bookmarks and shared links reproduce the same question and presentation for another authorized user.

## Files

| File | What it is |
| --- | --- |
| `ExplorerHeader.tsx` | The title — the saved search's name once one is open — the count, and the save buttons. |
| `ExplorerOverlays.tsx` | The drawers and dialogs the address opens: rules, saved searches, a preview, the save form, bulk. |
| `explorerUrl.ts` | The explorer's address, read: views, numbers, the tree and filters in the URL, and what a saved search stores. |
| `index.tsx` | Data Explorer is the canonical composition of platform query primitives. |
| `pickers.tsx` | Section the scanning modes by one field (§6). |
| `ResultsPanel.tsx` | The count, the tools and the rows — in the view the address asks for. |
| `SearchBar.tsx` | Rules (or the dataset), the search box, Ask, Search — and the "Try" chips on the start screen. |
| `StartPanels.tsx` | What you asked before and what you saved, as one compact line of chips under the search bar — never more than a row, so the results stay where the eye expects them. |
| `useExplorerCommands.tsx` | What this page can do, for the palette (§31). |
| `useExplorerNav.ts` | Writing the explorer's address: part of the question, a drawer in or out, a dataset, a saved search. |
| `useExplorerPage.ts` | Everything the explorer decides — the question, its answer, which drawer is open, what a save would store — with the URL as the only state that matters. |
| `useExplorerQuery.ts` | The question in the address, as a request, and its answer. |
| `useScannedRows.ts` | List and card modes accumulate pages instead of replacing them (§52). |

## Entry points and exports

- `index.tsx` — the folder's import: `default (DataExplorerPage)`
- `ExplorerHeader.tsx` — `ExplorerHeader`
- `ExplorerOverlays.tsx` — `ExplorerOverlays`
- `explorerUrl.ts` — `VIEW_OPTIONS`, `trySuggestions`, `savedQuestion`, `parseTree`, `parseFilters`, `asView`, `positiveInt`
- `pickers.tsx` — `GroupPicker`, `ColumnPicker`
- `ResultsPanel.tsx` — `ResultsPanel`, `ResultsTools`
- `SearchBar.tsx` — `SearchBar`, `QuestionChips`
- `StartPanels.tsx` — `RECENT_SHOWN`, `StartPanels`
- `useExplorerCommands.tsx` — `useExplorerCommands`
- `useExplorerNav.ts` — `useExplorerNav`
- `useExplorerPage.ts` — `useExplorerPage`
- `useExplorerQuery.ts` — `useExplorerQuery`
- `useScannedRows.ts` — `useScannedRows`

## Neighbours

Uses: [`src/api`](../../api/docs.md), [`src/commands`](../../commands/docs.md), [`src/components`](../../components/docs.md), [`src/components/assistant`](../../components/assistant/docs.md), [`src/components/explorer`](../../components/explorer/docs.md), [`src/components/explorer/AdvancedSearchDrawer`](../../components/explorer/AdvancedSearchDrawer/docs.md), [`src/components/explorer/ConditionBuilder`](../../components/explorer/ConditionBuilder/docs.md), [`src/components/explorer/ExplorerResults`](../../components/explorer/ExplorerResults/docs.md), [`src/components/explorer/SavedSearchDrawer`](../../components/explorer/SavedSearchDrawer/docs.md), [`src/components/explorer/SavedSearchForm`](../../components/explorer/SavedSearchForm/docs.md), [`src/components/explorer/conditionTree`](../../components/explorer/conditionTree/docs.md), [`src/components/icons`](../../components/icons/docs.md), [`src/components/records`](../../components/records/docs.md), [`src/hooks`](../../hooks/docs.md), [`src/lib`](../../lib/docs.md), [`src/settings`](../../settings/docs.md).

Used by: [`src/app/routes`](../../app/routes/docs.md).

Part of [`src/pages`](../docs.md).
