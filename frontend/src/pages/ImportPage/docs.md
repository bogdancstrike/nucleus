# `src/pages/ImportPage` — ImportPage

`/import` — loading a spreadsheet somebody exported from something else (§29).

## Files

| File | What it is |
| --- | --- |
| `DiscardRun.tsx` | Discard an import, or remove its record once the file is gone. |
| `History.tsx` | Earlier imports, so a draft can be picked up and a result looked at. |
| `importCopy.ts` | How often to look again while an execute is in flight. |
| `index.tsx` | `/import` — loading a spreadsheet somebody exported from something else (§29). |
| `MappingCard.tsx` | One control per column of the file, with its samples, choosing the field it fills. |
| `PreviewCard.tsx` | The checked rows, their counts, the problems as a file, and the import itself. |
| `PreviewTable.tsx` | The rows as the file has them, with each row's problems on the row. |
| `Start.tsx` | Step one: which dataset, and which file. |
| `useImportPage.ts` | The open run in the address, the local column mapping, and the four things done to a run. |
| `useRunMutations.ts` | The dataset a new file goes into. |
| `Wizard.tsx` | Steps two to four: map, check, run. |

## Entry points and exports

- `index.tsx` — the folder's import: `outcome`, `stepIndex`, `tone`, `whyNotExecute`, `default (ImportPage)`
- `DiscardRun.tsx` — `DiscardRun`
- `History.tsx` — `History`
- `importCopy.ts` — `WHILE_RUNNING_MS`, `STEPS`, `stepIndex`, `outcome`, `tone`, `STATUS_LABELS`, `whyNotExecute`, `fieldLabel`…
- `MappingCard.tsx` — `MappingCard`
- `PreviewCard.tsx` — `PreviewCard`
- `PreviewTable.tsx` — `PreviewTable`
- `Start.tsx` — `Start`
- `useImportPage.ts` — `useImportPage`
- `useRunMutations.ts` — `useRunMutations`
- `Wizard.tsx` — `Wizard`

## Neighbours

Uses: [`src/api`](../../api/docs.md), [`src/commands`](../../commands/docs.md), [`src/components`](../../components/docs.md), [`src/lib`](../../lib/docs.md).

Used by: [`src/app/routes`](../../app/routes/docs.md), [`src/pages/OnboardingPage/previews`](../OnboardingPage/previews/docs.md).

Part of [`src/pages`](../docs.md).
