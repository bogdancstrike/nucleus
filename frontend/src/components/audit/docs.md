# `src/components/audit` — Audit history

How a change is shown: the before → after diff, a record's history timeline, and the shared vocabulary for naming and colouring audit actions (§21).

## Files

| File | What it is |
| --- | --- |
| `AuditDiff.tsx` | The before → after diff, field by field (§21). |
| `AuditTimeline.tsx` | One record's history, as it appears on every entity detail page (§21, §48). |
| `vocabulary.ts` | How an audit action is named and coloured, decided once. |

## Tests

`AuditTimeline.test.tsx`.

## Entry points and exports

- `AuditDiff.tsx` — `AuditDiff`
- `AuditTimeline.tsx` — `AuditTimeline`
- `vocabulary.ts` — `actionColor`, `humaniseAction`, `resultColor`

## Neighbours

Uses: [`src/api`](../../api/docs.md), [`src/components`](../docs.md), [`src/components/feedback`](../feedback/docs.md), [`src/lib`](../../lib/docs.md).

Used by: [`src/components/automations/AutomationDrawer`](../automations/AutomationDrawer/docs.md), [`src/components/calendar/EventDrawer`](../calendar/EventDrawer/docs.md), [`src/components/kanban/CardDrawer`](../kanban/CardDrawer/docs.md), [`src/pages/AuditExplorerPage`](../../pages/AuditExplorerPage/docs.md), [`src/pages/EntityDetailPage`](../../pages/EntityDetailPage/docs.md), [`src/pages/OnboardingPage/previews`](../../pages/OnboardingPage/previews/docs.md), [`src/pages/UserDetailPage`](../../pages/UserDetailPage/docs.md), [`src/pages/entities/ProjectDeliveryPage`](../../pages/entities/ProjectDeliveryPage/docs.md), [`src/pages/entities/TaskDetailPage`](../../pages/entities/TaskDetailPage/docs.md), [`src/pages/entities/TicketConsolePage`](../../pages/entities/TicketConsolePage/docs.md), [`src/pages/showcase/docs/demos`](../../pages/showcase/docs/demos/docs.md), [`src/pages/showcase/docs/templates`](../../pages/showcase/docs/templates/docs.md).

Part of [`src/components`](../docs.md).
