# `src/app/tourStops` — Tour stops by area

The page tours (§77), one module per area of the product, each a map from route to its stops. `src/app/tours.ts` merges them into `TOURS` and owns `TourStop` and `tourFor`; `tours.test.ts` checks every target against the source.

## Files

| File | What it is |
| --- | --- |
| `admin.ts` | Tours of the administration pages for who and what: the admin home, users, roles, groups, organisations, tags and system settings |
| `exchange.ts` | Tours of the pages that move data in and out: files, the import wizard and exports |
| `insight.ts` | Tours of the pages that answer questions with numbers: dashboards, analytics, reports and the report builder, the chart builder, maps, alerts and the explorer |
| `operations.ts` | Tours of the administration pages that keep the platform running: jobs, logs, audit, API clients, integrations, data quality, health, feature flags, SLA targets, maintenance and forms |
| `personal.ts` | Tours of the reader's own pages: activity, notifications, announcements, favourites, settings and profile |
| `records.ts` | Tours of the record pages and the find pages: each dataset's list, the grid, compare, contracts and customer health, and global search, the catalogue and the relationship explorer |
| `start.ts` | Tours of the starting points: home, onboarding, the assistant and the AI pages, developers, and the showcase of components and templates |
| `work.ts` | Tours of the pages where work is planned and moved: kanban, calendar, timeline, sprints, workflows, time, approvals, mail, chat and the wiki |

## Entry points and exports

- `admin.ts` — `adminTours`
- `exchange.ts` — `exchangeTours`
- `insight.ts` — `insightTours`
- `operations.ts` — `operationsTours`
- `personal.ts` — `personalTours`
- `records.ts` — `recordsTours`
- `start.ts` — `startTours`
- `work.ts` — `workTours`

## Neighbours

Uses: [`src/app`](../docs.md).

Used by: [`src/app`](../docs.md).

Part of [`src/app`](../docs.md).
