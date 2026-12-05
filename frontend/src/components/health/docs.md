# `src/components/health` — System health

Dependency health over time (§24): the latency chart, a service's history card and detail, and their shared parts.

## Files

| File | What it is |
| --- | --- |
| `LatencyChart.tsx` | A dependency's latency across a window, on a real time axis (§24). |
| `ServiceHistoryCard.tsx` | One dependency, across a window of time (§24). |
| `ServiceHistoryDetail.tsx` | Everything about one service in the window: the figures, the full axis, every period of trouble. |
| `serviceParts.tsx` | The pieces a service's card and its detail dialog share. |
| `when.ts` | Short, readable moments for the health cards (§24). |

## Tests

`when.test.ts`.

## Entry points and exports

- `LatencyChart.tsx` — `LatencyChart`
- `ServiceHistoryCard.tsx` — `ServiceHistoryCard`
- `ServiceHistoryDetail.tsx` — `ServiceHistoryDetail`
- `serviceParts.tsx` — `lasted`, `Uptime`, `Checked`, `Band`, `IncidentRow`, `BandAxis`
- `when.ts` — `clock`, `dayName`, `shortWhen`, `shortRange`, `latency`, `ago`, `niceCeiling`

## Neighbours

Uses: [`src/api`](../../api/docs.md), [`src/app`](../../app/docs.md), [`src/components`](../docs.md), [`src/hooks`](../../hooks/docs.md), [`src/lib`](../../lib/docs.md), [`src/theme`](../../theme/docs.md).

Used by: [`src/pages/OnboardingPage/previews`](../../pages/OnboardingPage/previews/docs.md), [`src/pages/SystemPage`](../../pages/SystemPage/docs.md), [`src/pages/showcase/docs/demos`](../../pages/showcase/docs/demos/docs.md).

Part of [`src/components`](../docs.md).
