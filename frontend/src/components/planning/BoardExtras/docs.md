# `src/components/planning/BoardExtras` — BoardExtras

What the task board borrows from Jira and Taiga (§18): swimlanes, WIP limits, a card's cover, points, checklist progress, flag, epic and age, an inline "add a card" in every lane, templates, and keyboard shortcuts.

## Files

| File | What it is |
| --- | --- |
| `cardBits.tsx` | How long a card has sat in its lane, as Jira's dots: one per few days, red when stale. |
| `index.ts` | What the task board borrows from Jira and Taiga (§18): swimlanes, WIP limits, a card's cover, points, checklist progress, flag, epic and age, an inline "add a card" in every lane, templates, and keyboard shortcuts. |
| `laneLimits.tsx` | Set the work-in-progress limit of every lane at once. |
| `people.ts` | Everybody's name by id, for assignee swimlanes (the directory pages by fifty). |
| `QuickCreate.tsx` | The "+ Add a card" at the foot of a lane, which becomes an input. |
| `shortcuts.tsx` | The board's keys: `c` adds a card, `j`/`k` walk the cards, `/` searches, `?` lists them. |
| `swimlanes.ts` | The record field a swimlane is, so a drop across swimlanes can write it. |
| `TemplatePicker.tsx` | Pick a template, name the copy, choose the project — and the task exists. |

## Entry points and exports

- `index.ts` — the folder's import: `* from ./swimlanes`, `* from ./cardBits`, `* from ./laneLimits`, `QuickCreate`, `TemplatePicker`, `* from ./shortcuts`, `usePeopleNames`
- `cardBits.tsx` — `ageDots`, `AgeDots`, `CardBadges`, `WipBadge`
- `laneLimits.tsx` — `useLaneSettings`, `WipLimitsModal`
- `people.ts` — `usePeopleNames`
- `QuickCreate.tsx` — `QuickCreate`
- `shortcuts.tsx` — `useBoardShortcuts`, `ShortcutsModal`
- `swimlanes.ts` — `SWIMLANES`, `SWIMLANE_FIELD`, `PRIORITY_ORDER`, `laneKey`, `parseLane`, `swimOf`, `swimlaneOrder`
- `TemplatePicker.tsx` — `TemplatePickerInner`, `TemplatePicker`

## Neighbours

Uses: [`src/api`](../../../api/docs.md), [`src/api/planning`](../../../api/planning/docs.md), [`src/components/planning`](../docs.md), [`src/lib`](../../../lib/docs.md), [`src/settings`](../../../settings/docs.md).

Used by: [`src/pages/entities/TasksBoardPage`](../../../pages/entities/TasksBoardPage/docs.md).

Part of [`src/components/planning`](../docs.md).
