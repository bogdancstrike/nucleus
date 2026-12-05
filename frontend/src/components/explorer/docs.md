# `src/components/explorer` — The Data Explorer

Searching any dataset (§4): the condition builder and its tree, simple and advanced search, the results, chips reading the question back, saved searches, and a record's preview, content and relations.

## Files

| File | What it is |
| --- | --- |
| `AdvancedQueryBuilder.tsx` | The nested condition editor of §4 — `CONDITION AND ( CONDITION OR … )` |
| `ConditionChips.tsx` | The question on screen, read back as a row of chips (§4, §69) |
| `ExplorerSearch.tsx` | The explorer's search box: this dataset, and everywhere else (§4, §32) |
| `queryBuilderConfig.ts` | The bridge between the backend field catalogue and the query builder |
| `queryBuilderOperators.ts` | How the platform's filter operators map onto the query builder's, per field kind |
| `queryTree.ts` | Plain-JSON operations on a query-builder tree |
| `RecordContent.tsx` | Read long-form text as prose and structured attributes as labelled values |
| `RecordPreview.tsx` | Fetch a complete record beside its search results (§64) |
| `RecordReadError.tsx` | A record or its relationships, when the read failed (§34) |
| `RecordRelations.tsx` | What is attached to one record — as a picture, and as a list (§50, §64) |
| `SimpleSearch.tsx` | One box across every searchable field, with what you asked before (§4) |

## Folders

- [`src/components/explorer/AdvancedSearchDrawer`](AdvancedSearchDrawer/docs.md) — AdvancedSearchDrawer
- [`src/components/explorer/ConditionBuilder`](ConditionBuilder/docs.md) — ConditionBuilder
- [`src/components/explorer/ExplorerResults`](ExplorerResults/docs.md) — ExplorerResults
- [`src/components/explorer/SavedSearchDrawer`](SavedSearchDrawer/docs.md) — SavedSearchDrawer
- [`src/components/explorer/SavedSearchForm`](SavedSearchForm/docs.md) — SavedSearchForm
- [`src/components/explorer/conditionTree`](conditionTree/docs.md) — conditionTree

## Tests

`AdvancedSearchDrawer.cov.test.tsx`, `ConditionBuilder.test.tsx`, `ConditionBuilder.values.test.tsx`, `conditionTree.cov.test.ts`, `ExplorerResults.test.tsx`, `ExplorerSearch.test.tsx`, `queryBuilderConfig.test.ts`, `RecordPreview.test.tsx`, `SavedSearchForm.test.tsx`, `SimpleSearch.cov.test.tsx`.

## Entry points and exports

- `AdvancedQueryBuilder.tsx` — `AdvancedQueryBuilder`
- `ConditionChips.tsx` — `ConditionChips`
- `ExplorerSearch.tsx` — `ExplorerSearch`
- `queryBuilderConfig.ts` — `queryBuilderConfig`, `BUILDER_TYPE`, `builderOperator`, `builderOperators`
- `queryBuilderOperators.ts` — `BUILDER_TYPE`, `PRESENCE_AS_EMPTY`, `PRESENCE_AS_NULL`, `EQUALITY`, `ORDERING`, `MEMBERSHIP`, `OPERATOR_BY_TYPE`, `builderOperator`…
- `queryTree.ts` — `QueryNode`, `emptyTree`, `isEmptyTree`, `countRules`, `duplicateNode`
- `RecordContent.tsx` — `RecordContent`
- `RecordPreview.tsx` — `RecordPreview`
- `RecordReadError.tsx` — `RecordReadError`
- `RecordRelations.tsx` — `RecordRelations`
- `SimpleSearch.tsx` — `SimpleSearch`

## Neighbours

Uses: [`src/api`](../../api/docs.md), [`src/app`](../../app/docs.md), [`src/components`](../docs.md), [`src/components/graph`](../graph/docs.md), [`src/components/records`](../records/docs.md), [`src/hooks`](../../hooks/docs.md), [`src/lib`](../../lib/docs.md), [`src/settings`](../../settings/docs.md).

Used by: [`src/api`](../../api/docs.md), [`src/components/automations/AutomationDrawer`](../automations/AutomationDrawer/docs.md), [`src/components/automations/AutomationWizard`](../automations/AutomationWizard/docs.md), [`src/components/workflows/NodeInspector`](../workflows/NodeInspector/docs.md), [`src/pages/DataExplorerPage`](../../pages/DataExplorerPage/docs.md), [`src/pages/EntityDetailPage`](../../pages/EntityDetailPage/docs.md), [`src/pages/GlobalSearchPage`](../../pages/GlobalSearchPage/docs.md), [`src/pages/OnboardingPage/previews`](../../pages/OnboardingPage/previews/docs.md), [`src/pages/RelationshipExplorerPage`](../../pages/RelationshipExplorerPage/docs.md), [`src/pages/entities/OrdersLedgerPage`](../../pages/entities/OrdersLedgerPage/docs.md), [`src/pages/showcase/docs/templates`](../../pages/showcase/docs/templates/docs.md).

Part of [`src/components`](../docs.md).
