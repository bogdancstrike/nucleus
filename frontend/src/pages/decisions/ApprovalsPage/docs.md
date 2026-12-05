# `src/pages/decisions/ApprovalsPage` — ApprovalsPage

One queue for every "needs a decision" item: timesheets, access requests, edits a rule held back, reports somebody wants to publish. The scope is a place (pushed), the filters are filters (replaced), and the open request is a URL overlay so back closes it.

## Files

| File | What it is |
| --- | --- |
| `ApprovalDrawer.tsx` | The open request, from the address; its footer decides or withdraws it. |
| `approvalKinds.tsx` | The icon a provider names for its kind: the time-and-decisions set first, the design set otherwise. |
| `ApprovalRow.tsx` | One request in the queue, with its quick approve and reject. |
| `askDecision.tsx` | Confirm a decision, asking for a comment. |
| `describeRule.ts` | A rule as the sentence a reader checks it against. |
| `DetailBody.tsx` | One request in full: who asked, about what, what its provider sent, and its history. |
| `detailSections.tsx` | What a request's provider sent beyond the common facts, drawn by kind of detail rather than by kind of request. |
| `index.tsx` | One queue for every "needs a decision" item: timesheets, access requests, edits a rule held back, reports somebody wants to publish. |
| `Queue.tsx` | One scope of the inbox: filters, the requests, and the bulk bar once some are selected. |
| `QueueFilters.tsx` | Search, kind, requester and age — the queue's filters, in the address. |
| `RuleModal.tsx` | Add or change a rule: a dataset, a field and the condition that holds an edit back. |
| `RulesView.tsx` | The change rules: which edits are held back for a decision. |
| `useApprovalQueue.ts` | One scope of the queue: its filters, page, selection, and the decisions made from the list. |

## Entry points and exports

- `index.tsx` — the folder's import: `default (ApprovalsPage)`
- `ApprovalDrawer.tsx` — `ApprovalDrawer`
- `approvalKinds.tsx` — `KindIcon`, `Standing`, `SCOPES`
- `ApprovalRow.tsx` — `ApprovalRow`
- `askDecision.tsx` — `askDecision`
- `describeRule.ts` — `describeRule`
- `DetailBody.tsx` — `DetailBody`
- `detailSections.tsx` — `FactRow`, `DETAIL_SECTIONS`
- `Queue.tsx` — `Queue`
- `QueueFilters.tsx` — `QueueFilters`
- `RuleModal.tsx` — `RuleModal`
- `RulesView.tsx` — `RulesView`
- `useApprovalQueue.ts` — `useApprovalQueue`

## Neighbours

Uses: [`src/api`](../../../api/docs.md), [`src/app`](../../../app/docs.md), [`src/auth`](../../../auth/docs.md), [`src/commands`](../../../commands/docs.md), [`src/components`](../../../components/docs.md), [`src/components/icons`](../../../components/icons/docs.md), [`src/hooks`](../../../hooks/docs.md), [`src/lib`](../../../lib/docs.md), [`src/styles`](../../../styles/docs.md).

Used by: [`src/app/routes`](../../../app/routes/docs.md), [`src/pages/OnboardingPage/previews`](../../OnboardingPage/previews/docs.md).

Part of [`src/pages/decisions`](../docs.md).
