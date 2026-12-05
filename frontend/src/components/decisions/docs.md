# `src/components/decisions` — Time and decisions

Pieces of the time and decisions area shared across pages: the form renderer, SLA card, timers and time entries, subject picker, asking for access, and the held-edit helper.

## Files

| File | What it is |
| --- | --- |
| `AskForAccess.tsx` | "Ask for access" on a forbidden page: a request for the permission the page needed, routed to the people who grant permissions, in the approvals inbox. |
| `EntryModal.tsx` | A manual time entry: a duration, or a start and an end, on a day. |
| `FormRenderer.tsx` | An intake form as the person answering it sees it — the public page, an internal form and the designer's preview all render through this, so the preview is the form rather than a picture of it. |
| `held.ts` | A record edit a change rule held back comes back with `pending_approval` instead of being applied (Time & decisions). |
| `RecordTimer.tsx` | Start/stop on a task or a ticket, beside its Edit button. |
| `SubjectPicker.tsx` | "task:<uuid>" — one string so a Select can hold a subject of any kind. |
| `TicketSlaCard.tsx` | The ticket's SLA, as its policy computes it — shared by the card and the banner. |
| `TimerPill.tsx` | The header's timer: the running clock from any page, and the way to start or stop one without going to the timesheet. |
| `useTimer.ts` | The one running timer, wherever it is shown — the header pill, a task, a ticket. |

## Tests

`Timer.test.tsx`.

## Entry points and exports

- `AskForAccess.tsx` — `AskForAccess`
- `EntryModal.tsx` — `EntryModal`
- `FormRenderer.tsx` — `FormRenderer`
- `held.ts` — `heldMessage`
- `RecordTimer.tsx` — `RecordTimerButton`, `RecordTimeCard`
- `SubjectPicker.tsx` — `subjectKey`, `parseSubjectKey`, `SubjectPicker`
- `TicketSlaCard.tsx` — `useTicketSla`, `TicketSlaCard`
- `TimerPill.tsx` — `TimerPill`
- `useTimer.ts` — `useTimer`

## Neighbours

Uses: [`src/api`](../../api/docs.md), [`src/auth`](../../auth/docs.md), [`src/commands`](../../commands/docs.md), [`src/components`](../docs.md), [`src/components/icons`](../icons/docs.md), [`src/entities`](../../entities/docs.md), [`src/hooks`](../../hooks/docs.md), [`src/lib`](../../lib/docs.md), [`src/settings`](../../settings/docs.md), [`src/styles`](../../styles/docs.md).

Used by: [`src/components/ProblemPage`](../ProblemPage/docs.md), [`src/components/records`](../records/docs.md), [`src/components/records/RecordForm`](../records/RecordForm/docs.md), [`src/pages/OnboardingPage/previews`](../../pages/OnboardingPage/previews/docs.md), [`src/pages/decisions`](../../pages/decisions/docs.md), [`src/pages/decisions/TimePage`](../../pages/decisions/TimePage/docs.md), [`src/pages/decisions/formDesigner`](../../pages/decisions/formDesigner/docs.md), [`src/pages/entities/TaskDetailPage`](../../pages/entities/TaskDetailPage/docs.md), [`src/pages/entities/TicketConsolePage`](../../pages/entities/TicketConsolePage/docs.md).

Part of [`src/components`](../docs.md).
