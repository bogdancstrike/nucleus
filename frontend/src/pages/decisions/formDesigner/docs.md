# `src/pages/decisions/formDesigner` — The form designer's parts

The designer's palette, canvas, field inspector, field-type registry, preview, settings tab, submissions, actions and its data hook.

## Files

| File | What it is |
| --- | --- |
| `Designer.tsx` | A palette tool or a dragged field let go at a position. |
| `DesignerActions.tsx` | Copy the public link, remove, save, and publish or close — for a reader who manages forms. |
| `FieldCanvas.tsx` | The form's fields in order: a drop target for the palette, and rows to drag into order. |
| `FieldInspector.tsx` | The selected field's settings; which controls apply comes from its type's registry entry. |
| `fieldTypes.tsx` | The field types a form can hold — a registry the palette, the new-field defaults and the inspector all read. |
| `FormPreview.tsx` | The form as the people answering it will see it — the unsaved draft, drawn by the same renderer and in the same card as the public page, so conditions, required fields and the submit label can be tried before… |
| `FormSettingsTab.tsx` | What the form is and where it lives, and what happens to each answer. |
| `Palette.tsx` | The field types, to drag onto the form or click to add at the end. |
| `Submissions.tsx` | What came in through the form, by outcome, with a retry for the ones that failed. |
| `useFormDesigner.ts` | The form being designed: loaded or blank, its unsaved draft, and saving or removing it. |

## Entry points and exports

- `Designer.tsx` — `Designer`
- `DesignerActions.tsx` — `DesignerActions`
- `FieldCanvas.tsx` — `FieldCanvas`
- `FieldInspector.tsx` — `FieldInspector`
- `fieldTypes.tsx` — `FIELD_TYPES`, `fieldSpec`, `TYPE_LABEL`, `BLANK`, `newField`, `moved`
- `FormPreview.tsx` — `FormPreview`
- `FormSettingsTab.tsx` — `FormSettingsTab`
- `Palette.tsx` — `Palette`
- `Submissions.tsx` — `Submissions`
- `useFormDesigner.ts` — `useFormDesigner`

## Neighbours

Uses: [`src/api`](../../../api/docs.md), [`src/commands`](../../../commands/docs.md), [`src/components`](../../../components/docs.md), [`src/components/decisions`](../../../components/decisions/docs.md), [`src/components/icons`](../../../components/icons/docs.md), [`src/lib`](../../../lib/docs.md), [`src/settings`](../../../settings/docs.md).

Used by: [`src/pages/decisions`](../docs.md).

Part of [`src/pages/decisions`](../docs.md).
