# `src/components/dashboards/widgets` — Widget bodies

Which body draws each widget kind (`registry.tsx`), with the shared fitting, subject and error pieces; the bodies themselves are in `bodies/`, `ai/` and `modules/`, the configure form in `modal/`.

## Files

| File | What it is |
| --- | --- |
| `Fit.tsx` | A chart as tall as the card has room for. |
| `registry.tsx` | Which body draws each widget kind (§45). |
| `subject.ts` | Whether a widget yet knows *what* it is about. |
| `WidgetError.tsx` | Why this one card is empty, in place. |

## Folders

- [`src/components/dashboards/widgets/ai`](ai/docs.md) — AI widgets
- [`src/components/dashboards/widgets/bodies`](bodies/docs.md) — Data widget bodies
- [`src/components/dashboards/widgets/modal`](modal/docs.md) — The widget configure form
- [`src/components/dashboards/widgets/modules`](modules/docs.md) — modules

## Entry points and exports

- `Fit.tsx` — `Fit`
- `registry.tsx` — `BODIES`
- `subject.ts` — `hasSubject`
- `WidgetError.tsx` — `WidgetError`

## Neighbours

Uses: [`src/api`](../../../api/docs.md), [`src/components/insights`](../../insights/docs.md).

Used by: [`src/components/dashboards`](../docs.md).

Part of [`src/components/dashboards`](../docs.md).
