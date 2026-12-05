# `src/pages/admin` — Administration pages

`/admin` and the pages under it: the admin home (an index of the areas the reader may open) and one folder per area — people, roles, groups, organisations, integrations, flags, jobs, logs, quality, maintenance, API clients and more.

## Files

| File | What it is |
| --- | --- |
| `AdminHomePage.tsx` | `/admin` — the administration area's own index (§11, §20). |

## Folders

- [`src/pages/admin/ApiClientsPage`](ApiClientsPage/docs.md) — ApiClientsPage
- [`src/pages/admin/FlagsPage`](FlagsPage/docs.md) — FlagsPage
- [`src/pages/admin/GroupsPage`](GroupsPage/docs.md) — GroupsPage
- [`src/pages/admin/IntegrationsPage`](IntegrationsPage/docs.md) — IntegrationsPage
- [`src/pages/admin/JobsPage`](JobsPage/docs.md) — JobsPage
- [`src/pages/admin/LogsPage`](LogsPage/docs.md) — LogsPage
- [`src/pages/admin/MaintenancePage`](MaintenancePage/docs.md) — MaintenancePage
- [`src/pages/admin/OrganizationsPage`](OrganizationsPage/docs.md) — OrganizationsPage
- [`src/pages/admin/QualityPage`](QualityPage/docs.md) — QualityPage
- [`src/pages/admin/SettingsPage`](SettingsPage/docs.md) — SettingsPage
- [`src/pages/admin/TagsPage`](TagsPage/docs.md) — TagsPage

## Tests

`AdminPages.test.tsx`, `ApiClientsPage.oneClient.test.tsx`, `ApiClientsPage.test.tsx`, `FlagsPage.test.tsx`, `GroupsPage.grants.test.tsx`, `GroupsPage.test.tsx`, `IntegrationsPage.oneIntegration.test.tsx`, `IntegrationsPage.test.tsx`, `JobsPage.test.tsx`, `JobsPage.whatMayDone.test.tsx`, `LogsPage.more.test.tsx`, `LogsPage.oneLinesDetail.test.tsx`, `LogsPage.test.tsx`, `MaintenancePage.test.tsx`, `OrganizationsPage.changingStructure.test.tsx`, `OrganizationsPage.test.tsx`, `QualityPage.test.tsx`, `SettingsPage.more.test.tsx`, `TagsPage.test.tsx`.

## Entry points and exports

- `AdminHomePage.tsx` — `destinations`, `default (AdminHomePage)`

## Neighbours

Uses: [`src/api`](../../api/docs.md), [`src/auth`](../../auth/docs.md), [`src/commands`](../../commands/docs.md), [`src/components`](../../components/docs.md), [`src/framework`](../../framework/docs.md), [`src/lib`](../../lib/docs.md).

Used by: [`src/app/routes`](../../app/routes/docs.md), [`src/pages/OnboardingPage/previews`](../OnboardingPage/previews/docs.md).

Part of [`src/pages`](../docs.md).
