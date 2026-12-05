# `src/pages/DashboardPage/parts` — Organisation dashboard sections

The organisation dashboard's sections: header, alert strip, KPI grid, chart grid and the quiet panels line.

## Files

| File | What it is |
| --- | --- |
| `AlertStrip.tsx` | Only what is actually wrong, each one clickable (§66). |
| `ChartGrid.tsx` | The charts (§2, §44), packed so every row is full, with recent activity as the last cell. |
| `DashboardHeader.tsx` | The title, how fresh the numbers are, and the period they cover. |
| `KpiGrid.tsx` | The KPI row (§2), as many equal columns as the width allows and the count divides into. |
| `QuietPanels.tsx` | The panels with nothing in this period, named in one quiet line. |

## Entry points and exports

- `AlertStrip.tsx` — `AlertStrip`
- `ChartGrid.tsx` — `ChartGrid`
- `DashboardHeader.tsx` — `DashboardHeader`
- `KpiGrid.tsx` — `KpiGrid`
- `QuietPanels.tsx` — `QuietPanels`

## Neighbours

Uses: [`src/components`](../../../components/docs.md), [`src/entities`](../../../entities/docs.md), [`src/pages/DashboardPage`](../docs.md).

Used by: [`src/pages/DashboardPage`](../docs.md).

Part of [`src/pages/DashboardPage`](../docs.md).
