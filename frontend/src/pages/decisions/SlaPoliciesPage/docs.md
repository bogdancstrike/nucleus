# `src/pages/decisions/SlaPoliciesPage` — SlaPoliciesPage

SLA policies: which tickets, what targets, whose hours, what happens when a ticket is running late. Saving any of it recomputes every ticket's clock, so the ticket pages and every report agree the moment it is saved.

## Files

| File | What it is |
| --- | --- |
| `CalendarCard.tsx` | One business calendar: its zone, its open hours per day, and who uses it. |
| `CalendarModal.tsx` | A calendar's stored spans as one open–close range per day, for the pickers. |
| `index.tsx` | SLA policies: which tickets, what targets, whose hours, what happens when a ticket is running late. |
| `PolicyCard.tsx` | One policy: its rank, the tickets it matches, its targets, and what happens when they slip. |
| `PolicyDrawer.tsx` | Add or change a policy: the tickets it matches, its targets, hours and escalation steps. |
| `slaCopy.ts` | Which tickets a policy matches, as the pills on its card. |
| `useSlaPage.ts` | The policies and calendars, the open policy, and applying, reordering and toggling. |

## Entry points and exports

- `index.tsx` — the folder's import: `default (SlaPoliciesPage)`
- `CalendarCard.tsx` — `CalendarCard`
- `CalendarModal.tsx` — `CalendarModal`
- `PolicyCard.tsx` — `PolicyCard`
- `PolicyDrawer.tsx` — `PolicyDrawer`
- `slaCopy.ts` — `PRIORITIES`, `DAYS`, `ACTION_LABEL`, `TARGET_LABEL`, `words`, `conditionLabels`, `initialPolicy`, `policyBody`
- `useSlaPage.ts` — `useSlaPage`

## Neighbours

Uses: [`src/api`](../../../api/docs.md), [`src/app`](../../../app/docs.md), [`src/commands`](../../../commands/docs.md), [`src/components`](../../../components/docs.md), [`src/components/icons`](../../../components/icons/docs.md), [`src/hooks`](../../../hooks/docs.md), [`src/lib`](../../../lib/docs.md), [`src/styles`](../../../styles/docs.md).

Used by: [`src/app/routes`](../../../app/routes/docs.md).

Part of [`src/pages/decisions`](../docs.md).
