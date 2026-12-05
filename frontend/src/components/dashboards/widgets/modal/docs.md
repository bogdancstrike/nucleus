# `src/components/dashboards/widgets/modal` — The widget configure form

The fields of the add/configure widget modal: the kind tiles and select, the dataset, module, saved-subject and AI fields, the title, the values mapping and a live preview of the widget.

## Files

| File | What it is |
| --- | --- |
| `AiFields.tsx` | What an AI widget is told. |
| `configFor.ts` | The configure form's values: whatever the fields hold, by name. |
| `DatasetFields.tsx` | Every picture a `CHART` widget may name — the chart builder's own list. |
| `KindSelect.tsx` | The kind, still changeable on the form: one dropdown, grouped by family. |
| `KindTiles.tsx` | The first step of adding a widget: the kinds as a grid of tiles, shelf by shelf. |
| `ModalTitle.tsx` | The modal's heading: the widget being configured, or which step of adding one. |
| `ModuleFields.tsx` | The module options, per kind. |
| `SavedSubjectField.tsx` | What the reader has already made, for the kinds that draw one. |
| `WidgetFields.tsx` | The configure form's fields: the name first, then the kind, then whatever that kind asks — its subject, the question put to a dataset, or the options of the page a module mirrors. |
| `WidgetPreview.tsx` | A card in a preview cannot be moved, so the moves are refused rather than absent: `WidgetCard` takes them whether or not it is editable, and passing handlers that quietly do nothing would be a control that looks live. |

## Entry points and exports

- `AiFields.tsx` — `AI_FIELDS`
- `configFor.ts` — `initialValues`, `configFor`
- `DatasetFields.tsx` — `DatasetFields`
- `KindSelect.tsx` — `KindSelect`
- `KindTiles.tsx` — `KindTiles`
- `ModalTitle.tsx` — `ModalTitle`
- `ModuleFields.tsx` — `MODULE_FIELDS`
- `SavedSubjectField.tsx` — `SavedSubjectField`, `isSaved`
- `WidgetFields.tsx` — `WidgetFields`
- `WidgetPreview.tsx` — `WidgetPreview`

## Neighbours

Uses: [`src/api`](../../../../api/docs.md), [`src/components`](../../../docs.md), [`src/components/dashboards`](../../docs.md), [`src/components/dashboards/grid`](../../grid/docs.md), [`src/components/dashboards/kinds`](../../kinds/docs.md), [`src/components/dashboards/widgets`](../docs.md), [`src/components/genui`](../../../genui/docs.md), [`src/lib`](../../../../lib/docs.md).

Used by: [`src/components/dashboards`](../../docs.md).

Part of [`src/components/dashboards/widgets`](../docs.md).
