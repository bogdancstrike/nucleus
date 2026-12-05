# `src/components/docs` — The wiki

Wiki pages (§48): blocks and their editor/view (subfolders), the page tree, history, new-page modal, record picker and meeting notes.

## Files

| File | What it is |
| --- | --- |
| `blocks.tsx` | What each wiki block *is* (§48): its name, what it is for, and how a new one starts. |
| `HistoryDrawer.tsx` | A page's history (§48): every save, newest first, any of which can be read and made current again. |
| `MeetingNotes.tsx` | Meeting notes on a calendar event (§49): the pages taken in it, and "Take notes", which opens the existing page or files a new one in the Meetings space — pre-filled with who was invited and what the event says it is… |
| `NewPageModal.tsx` | A new page (§48): where it goes, what it starts from, and what it is called. |
| `PageTree.tsx` | A space's pages as a tree (§48), dragged to reorder or nest. |
| `RecordPicker.tsx` | Find a record to mention or link (§48) — through global search, so it finds whatever the reader would find on `/find/global` and nothing they could not. |

## Folders

- [`src/components/docs/BlockEditor`](BlockEditor/docs.md) — BlockEditor
- [`src/components/docs/BlockView`](BlockView/docs.md) — BlockView
- [`src/components/docs/DocView`](DocView/docs.md) — DocView

## Tests

`docs.test.tsx`.

## Entry points and exports

- `blocks.tsx` — `DOC_BLOCKS`, `DOC_BLOCK_ORDER`, `blockId`, `newDocBlock`, `RECORD_PATHS`, `recordPath`, `RECORD_LABELS`, `itemText`
- `HistoryDrawer.tsx` — `HistoryDrawer`
- `MeetingNotes.tsx` — `MeetingNotes`
- `NewPageModal.tsx` — `NewPageModal`
- `PageTree.tsx` — `buildTree`, `moveFromDrop`, `PageTree`
- `RecordPicker.tsx` — `RecordPicker`

## Neighbours

Uses: [`src/api`](../../api/docs.md), [`src/api/docs`](../../api/docs/docs.md), [`src/app`](../../app/docs.md), [`src/components`](../docs.md), [`src/components/icons`](../icons/docs.md), [`src/hooks`](../../hooks/docs.md), [`src/lib`](../../lib/docs.md), [`src/settings`](../../settings/docs.md), [`src/styles`](../../styles/docs.md).

Used by: [`src/components/calendar/EventDrawer`](../calendar/EventDrawer/docs.md), [`src/pages/DocsPage`](../../pages/DocsPage/docs.md).

Part of [`src/components`](../docs.md).
