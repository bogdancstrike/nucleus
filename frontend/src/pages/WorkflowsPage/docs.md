# `src/pages/WorkflowsPage` — WorkflowsPage

`/workflows` — condition → action automation (§49).

## Files

| File | What it is |
| --- | --- |
| `index.tsx` | `/workflows` — condition → action automation (§49). |
| `ruleColumns.tsx` | What a rule watches, how loud it is, what it does, how quiet it stays, and whether it works. |
| `ruleCopy.ts` | How a rule is doing, in words. |
| `useWorkflowsPage.ts` | The automations, the open one in the address, and switching, rehearsing, withdrawing and building one. |

## Entry points and exports

- `index.tsx` — the folder's import: `firingSummary`, `default (WorkflowsPage)`
- `ruleColumns.tsx` — `ruleColumns`
- `ruleCopy.ts` — `firingSummary`, `oneLine`, `cooldownLabel`
- `useWorkflowsPage.ts` — `useWorkflowsPage`

## Neighbours

Uses: [`src/api`](../../api/docs.md), [`src/commands`](../../commands/docs.md), [`src/components`](../../components/docs.md), [`src/components/automations/AutomationDrawer`](../../components/automations/AutomationDrawer/docs.md), [`src/components/automations/AutomationWizard`](../../components/automations/AutomationWizard/docs.md), [`src/components/workflows/graph`](../../components/workflows/graph/docs.md), [`src/hooks`](../../hooks/docs.md), [`src/lib`](../../lib/docs.md), [`src/settings`](../../settings/docs.md), [`src/styles`](../../styles/docs.md).

Used by: [`src/app/routes`](../../app/routes/docs.md).

Part of [`src/pages`](../docs.md).
