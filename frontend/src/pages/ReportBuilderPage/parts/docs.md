# `src/pages/ReportBuilderPage/parts` — Report composer sections

The report document composer's parts: the outline, the paper, the inspector and block settings, chart questions, page settings, dialogs and the gallery card.

## Files

| File | What it is |
| --- | --- |
| `blockFields.tsx` | The block settings registry: which controls each block kind shows (§28). |
| `BlockOutline.tsx` | What the document is made of, in order, with the controls to add and move blocks. |
| `BlockSettings.tsx` | What one block shows. |
| `ChartQuestion.tsx` | A chart block's question, composed in the rail (§28). |
| `ComposeDialog.tsx` | Have a first draft written, from one dataset (§28). |
| `DocumentCard.tsx` | One document in the gallery. |
| `DocumentPaper.tsx` | The document itself, drawn from the endpoints that answer each block. |
| `EditorHeader.tsx` | The document's name, its state, and save, export, copy and settings. |
| `Inspector.tsx` | The selected block's settings, or the paper's. |
| `PageSettings.tsx` | The paper, and the furniture printed on every page of it. |
| `SettingsDialog.tsx` | The document itself: its name and what it is for. |

## Entry points and exports

- `blockFields.tsx` — `BLOCK_FIELDS`, `CAPTIONED`
- `BlockOutline.tsx` — `BlockOutline`
- `BlockSettings.tsx` — `BlockSettings`
- `ChartQuestion.tsx` — `ChartQuestion`
- `ComposeDialog.tsx` — `ComposeDialog`
- `DocumentCard.tsx` — `DocumentCard`
- `DocumentPaper.tsx` — `DocumentPaper`
- `EditorHeader.tsx` — `EditorHeader`
- `Inspector.tsx` — `Inspector`
- `PageSettings.tsx` — `PageSettings`
- `SettingsDialog.tsx` — `SettingsDialog`

## Neighbours

Uses: [`src/api`](../../../api/docs.md), [`src/components`](../../../components/docs.md), [`src/components/charts`](../../../components/charts/docs.md), [`src/components/documents`](../../../components/documents/docs.md), [`src/lib`](../../../lib/docs.md), [`src/pages/ReportBuilderPage`](../docs.md).

Used by: [`src/pages/ReportBuilderPage`](../docs.md).

Part of [`src/pages/ReportBuilderPage`](../docs.md).
