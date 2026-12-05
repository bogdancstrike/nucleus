# `src/components/explorer/ConditionBuilder` — ConditionBuilder

The condition builder of the Data Explorer (§4) — rules and nested AND / OR groups, drawn the way the glass design draws them: a root card, rules as white pill rows, nested groups as tinted brackets with a coloured rail, the connective printed between every pair of siblings.

## Files

| File | What it is |
| --- | --- |
| `context.ts` | What every node of the builder shares: the tree, the fields, the edit dispatch and the drag in progress. |
| `fieldMeta.ts` | `IN_PROGRESS` is a database value; `In progress` is what a person reads. |
| `GroupBox.tsx` | One group, as a box: a header line — **All of / Any of**, a **Not** box, and on the right **+ Condition**, **Group** and (nested) a red bin — then one row per condition or nested group. |
| `index.tsx` | The condition builder of the Data Explorer (§4) — rules and nested AND / OR groups, drawn the way the glass design draws them: a root card, rules as white pill rows, nested groups as tinted brackets with a coloured… |
| `moveItems.ts` | "Move up" / "Move down" / "Move out" menu items — the keyboard's drag and drop. |
| `RuleRow.tsx` | One filter on one line: [field] [operator] [value] [⋯] [×]. |
| `ValueEditor.tsx` | Exports `ValueEditor`. |

## Entry points and exports

- `index.tsx` — the folder's import: `fieldIcon`, `fieldKindLabel`, `humanise`, `ConditionBuilder`
- `fieldMeta.ts` — `DATE_FORMAT`, `fieldIcon`, `fieldKindLabel`, `humanise`
- `GroupBox.tsx` — `GroupBox`
- `moveItems.ts` — `moveItems`, `findParent`
- `RuleRow.tsx` — `RuleRow`
- `ValueEditor.tsx` — `ValueEditor`

## Neighbours

Uses: [`src/api`](../../../api/docs.md), [`src/components/explorer`](../docs.md), [`src/components/explorer/conditionTree`](../conditionTree/docs.md), [`src/components/icons`](../../icons/docs.md), [`src/lib`](../../../lib/docs.md).

Used by: [`src/components/explorer`](../docs.md), [`src/components/explorer/AdvancedSearchDrawer`](../AdvancedSearchDrawer/docs.md), [`src/pages/DataExplorerPage`](../../../pages/DataExplorerPage/docs.md), [`src/pages/OnboardingPage/previews`](../../../pages/OnboardingPage/previews/docs.md), [`src/pages/showcase/docs/templates`](../../../pages/showcase/docs/templates/docs.md).

Part of [`src/components/explorer`](../docs.md).
