# `src/pages/showcase/docs/entries` — Component documentation entries

The prose of the component documentation, one module per section of `/showcase/components`: purpose, when to reach for it, and the props. `registry.ts` concatenates them in order, after which the framework entries follow; `registry.test.ts` checks each prop table against the component's source.

## Files

| File | What it is |
| --- | --- |
| `dataDisplay.ts` | Showcase entries for the components that display data: tables, lists, cards, tags, values and their kin |
| `dataEntry.ts` | Showcase entries for the components that take input: fields, pickers, uploads and forms |
| `feedback.ts` | Showcase entries for feedback: alerts, progress, empty and error states, toasts and skeletons |
| `foundations.ts` | Showcase entries for the foundations, layout and navigation components |
| `overlays.ts` | Showcase entries for charts and for overlays: modals, drawers, popovers and tooltips |
| `patterns.ts` | Showcase entries for the Nucleus patterns: the composite pieces this platform builds its pages from |

## Entry points and exports

- `dataDisplay.ts` — `dataDisplayEntries`
- `dataEntry.ts` — `dataEntryEntries`
- `feedback.ts` — `feedbackEntries`
- `foundations.ts` — `foundationsEntries`
- `overlays.ts` — `overlaysEntries`
- `patterns.ts` — `patternsEntries`

## Neighbours

Uses: [`src/pages/showcase/docs`](../docs.md).

Used by: [`src/pages/showcase/docs`](../docs.md).

Part of [`src/pages/showcase/docs`](../docs.md).
