# `src/pages/ActivityPage/parts` — Activity page sections

The activity page's sections: the feed, its filters, the kind strip and the period summary.

## Files

| File | What it is |
| --- | --- |
| `FeedCard.tsx` | The feed itself, newest first. |
| `FeedFilters.tsx` | The feed's filters: period, actor, search. |
| `KindStrip.tsx` | Every kind, its count over the whole match, and the filter. |
| `PeriodContext.tsx` | What the period looks like: per day, by kind, by person. |

## Entry points and exports

- `FeedCard.tsx` — `FeedCard`
- `FeedFilters.tsx` — `FeedFilters`
- `KindStrip.tsx` — `KindStrip`
- `PeriodContext.tsx` — `PeriodContext`

## Neighbours

Uses: [`src/components`](../../../components/docs.md), [`src/pages/ActivityPage`](../docs.md).

Used by: [`src/pages/ActivityPage`](../docs.md), [`src/pages/OnboardingPage/previews`](../../OnboardingPage/previews/docs.md).

Part of [`src/pages/ActivityPage`](../docs.md).
