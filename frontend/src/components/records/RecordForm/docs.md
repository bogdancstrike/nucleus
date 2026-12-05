# `src/components/records/RecordForm` — RecordForm

The create and edit form every entity shares (§9).

## Files

| File | What it is |
| --- | --- |
| `FieldControl.tsx` | How one declared field is drawn. |
| `fields.ts` | The declaration one control is built from, whichever endpoint published it. |
| `index.tsx` | The create and edit form every entity shares (§9). |
| `RecordPicker.tsx` | Pick a record from the dataset a foreign key points at. |
| `StructuredValue.tsx` | A structured field, edited as the JSON it is. |

## Entry points and exports

- `index.tsx` — the folder's import: `RecordForm`
- `FieldControl.tsx` — `FieldControl`
- `fields.ts` — `wide`, `referenceLabel`, `editableFields`, `creatableFields`, `onlyChanged`, `wireValue`, `singular`
- `RecordPicker.tsx` — `RecordPicker`
- `StructuredValue.tsx` — `StructuredValue`

## Neighbours

Uses: [`src/api`](../../../api/docs.md), [`src/components`](../../docs.md), [`src/components/decisions`](../../decisions/docs.md), [`src/hooks`](../../../hooks/docs.md), [`src/lib`](../../../lib/docs.md).

Used by: [`src/components/records`](../docs.md).

Part of [`src/components/records`](../docs.md).
