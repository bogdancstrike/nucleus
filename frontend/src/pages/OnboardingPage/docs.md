# `src/pages/OnboardingPage` — OnboardingPage

`/onboarding` — Getting started (§38): a tour of Nucleus.

## Files

| File | What it is |
| --- | --- |
| `AiPreview.tsx` | Answers as the assistant draws them — the chat's own message bubbles and rich answers, fed fixed examples (`examples.ts`), so what the guide shows is what the assistant does. |
| `examples.ts` | Example assistant answers for the tour, written here rather than asked of a model: they cost no tokens, never change under a test, and are drawn by the same `RichAnswer` the chat uses — so what the tour shows is what… |
| `GuidedTour.tsx` | The guided tour of Nucleus: a rail of stops (a picker on a phone), the current stop (`StopDetail`) with what it does, when to use it, an example and the way on — open the page, take that page's own tour, or the next… |
| `index.tsx` | `/onboarding` — Getting started (§38): a tour of Nucleus. |
| `StopDetail.tsx` | One stop of the tour: what the feature does, when to use it, an example, what to try, any example answers, and the ways on. |
| `stops.ts` | The guided tour of Nucleus on /onboarding: the parts worth a stop, in the order a newcomer gets the most from them. |
| `stopsAdmin.ts` | The tour's last part: moving data, the keyboard, and running the place. |
| `stopsFind.ts` | The tour's first half: asking, finding and analysing. |
| `stopsWork.ts` | The tour's second half: arranging, doing, moving data and running the place. |
| `useGuide.ts` | The guided tour's state. |
| `useHomeCard.ts` | The getting-started card on Home: whether it is shown, and hiding or restoring it. |

## Folders

- [`src/pages/OnboardingPage/previews`](previews/docs.md) — previews

## Tests

`GuidedTour.test.tsx`.

## Entry points and exports

- `index.tsx` — the folder's import: `default (OnboardingPage)`
- `AiPreview.tsx` — `EXAMPLE_ANSWER`, `AiPreview`
- `examples.ts` — `EXAMPLES`, `EXAMPLE_ANSWER`
- `GuidedTour.tsx` — `GuidedTour`
- `StopDetail.tsx` — `StopDetail`
- `stops.ts` — `GUIDE_STOPS`, `requirementFor`, `hasTour`
- `stopsAdmin.ts` — `ADMIN_STOPS`
- `stopsFind.ts` — `FIND_STOPS`
- `stopsWork.ts` — `WORK_STOPS`
- `useGuide.ts` — `useGuide`
- `useHomeCard.ts` — `useHomeCard`

## Neighbours

Uses: [`src/api`](../../api/docs.md), [`src/app`](../../app/docs.md), [`src/app/navigation`](../../app/navigation/docs.md), [`src/auth`](../../auth/docs.md), [`src/commands`](../../commands/docs.md), [`src/components/assistant/chat`](../../components/assistant/chat/docs.md), [`src/framework`](../../framework/docs.md), [`src/lib`](../../lib/docs.md), [`src/settings`](../../settings/docs.md), [`src/styles`](../../styles/docs.md).

Used by: [`src/app/routes`](../../app/routes/docs.md).

Part of [`src/pages`](../docs.md).
