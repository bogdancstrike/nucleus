# `src/components/automations/AutomationWizard` — AutomationWizard

Creating an automation, in four steps (§10, §49).

## Files

| File | What it is |
| --- | --- |
| `index.tsx` | Creating an automation, in four steps (§10, §49). |
| `useAutomationWizard.ts` | Called once the rule exists, so closing no longer asks about discarding it. |
| `wizardRules.ts` | Why the wizard cannot advance from a given step, or null when it can. |
| `WizardSteps.tsx` | Step two: the condition, in the advanced search's own editor. |

## Entry points and exports

- `index.tsx` — the folder's import: `stepProblem`, `AutomationWizard`
- `useAutomationWizard.ts` — `useAutomationWizard`
- `wizardRules.ts` — `stepProblem`, `STEPS`
- `WizardSteps.tsx` — `ConditionStep`, `RehearsalStep`

## Neighbours

Uses: [`src/api`](../../../api/docs.md), [`src/components/automations`](../docs.md), [`src/components/automations/ActionListEditor`](../ActionListEditor/docs.md), [`src/components/explorer`](../../explorer/docs.md), [`src/hooks`](../../../hooks/docs.md), [`src/lib`](../../../lib/docs.md).

Used by: [`src/pages/WorkflowsPage`](../../../pages/WorkflowsPage/docs.md).

Part of [`src/components/automations`](../docs.md).
