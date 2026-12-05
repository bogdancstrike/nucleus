# `src/components/automations/AutomationDrawer` — AutomationDrawer

An automation, opened (§49, §51).

## Files

| File | What it is |
| --- | --- |
| `AutomationHead.tsx` | The name (editable for its author), what it watches, the canvas, and on or off. |
| `AutomationSettings.tsx` | The cooldowns worth offering, with what each one means for the noise. |
| `DrawerActions.tsx` | Dry run, always available — reading what a rule would do is how somebody decides whether to switch it on — and running it for real behind it. |
| `Field.tsx` | A labelled value; a hint, when there is one, is the label's tooltip. |
| `index.tsx` | An automation, opened (§49, §51). |
| `sections.tsx` | The condition, edited with the advanced search's builder, beside the server's rendering of it. |
| `useAutomationDrawer.ts` | One automation: the rule, its dataset's fields, the section shown, the latest run, and the writes. |

## Entry points and exports

- `index.tsx` — the folder's import: `AutomationDrawer`
- `AutomationHead.tsx` — `AutomationHead`
- `AutomationSettings.tsx` — `AutomationSettings`
- `DrawerActions.tsx` — `DrawerActions`
- `Field.tsx` — `Field`
- `sections.tsx` — `SECTIONS`
- `useAutomationDrawer.ts` — `useAutomationDrawer`

## Neighbours

Uses: [`src/api`](../../../api/docs.md), [`src/app`](../../../app/docs.md), [`src/components/audit`](../../audit/docs.md), [`src/components/automations`](../docs.md), [`src/components/automations/ActionListEditor`](../ActionListEditor/docs.md), [`src/components/explorer`](../../explorer/docs.md), [`src/lib`](../../../lib/docs.md).

Used by: [`src/pages/WorkflowsPage`](../../../pages/WorkflowsPage/docs.md).

Part of [`src/components/automations`](../docs.md).
