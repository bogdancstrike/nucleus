# `src/app/tour` — Page-tour helpers

What the guided page tour (`PageTour`, stops in `app/tours.ts`) needs at run time: which stops have a target on screen, and keeping AntD's spotlight on its target while the page moves.

## Files

| File | What it is |
| --- | --- |
| `resolveStops.ts` | Which of a tour's stops can be shown, resolved when the tour starts (§77). |
| `useFollowTarget.ts` | Keep AntD's spotlight on its target while the tour is open. |

## Tests

`useFollowTarget.test.tsx`.

## Entry points and exports

- `resolveStops.ts` — `targetOf`, `availableStops`, `pointsAtSomething`, `resolveStops`
- `useFollowTarget.ts` — `pinAwayFromHole`, `useFollowTarget`

## Neighbours

Uses: [`src/app`](../docs.md).

Used by: [`src/app`](../docs.md).

Part of [`src/app`](../docs.md).
