# `src/components` — Shared components

The components more than one page uses. Single files here are the product-wide primitives (PageHeader, EmptyState, FailureAlert, StatusTag, StatCard, ChartCard, PersonAvatar, NxIcon…); each subfolder is one feature's components (dashboards, explorer, kanban, calendar, assistant, collaboration…), used by its pages and by the showcase.

## Files

| File | What it is |
| --- | --- |
| `AutoRefresh.tsx` | "Refreshed a minute ago", and how often to do it again (§53). |
| `ChartCard.tsx` | A chart that can always be read as a table. |
| `CollapseAllToggle.tsx` | One small control that folds or unfolds every section of a side menu. |
| `EdgeTag.tsx` | A chip whose colour is *data*, drawn so the label stays readable (§55). |
| `EmptyState.tsx` | The state a data view spends more time in than anyone expects (§34). |
| `ExportButton.tsx` | "Export" on any list (§30). |
| `FailureAlert.tsx` | The failure state, once, for every data view that has one (§34, §76). |
| `HighlightedText.tsx` | Marks where a search term occurs in a value (§6). |
| `NameModal.tsx` | The plain modal, for a create whose whole decision is one word (§33, §10). |
| `NxIcon.tsx` | The design's stroke icons (Claude Design "Nucleus app shell"). |
| `PageHeader.tsx` | One header for every page: title, one line of context, actions on the right. |
| `PeoplePicker.tsx` | Pick colleagues by name, from the directory rather than from a list of ids. |
| `PersonAvatar.tsx` | A person's face, or their initials (§64). |
| `StatCard.tsx` | Whether a movement should read as good news. |
| `StatusTag.tsx` | A record's state, coloured in a way that can be read (§55, §59). |

## Folders

- [`src/components/CommandPalette`](CommandPalette/docs.md) — CommandPalette
- [`src/components/ProblemPage`](ProblemPage/docs.md) — ProblemPage
- [`src/components/analysis`](analysis/docs.md) — The analysis question bar
- [`src/components/announcements`](announcements/docs.md) — Announcements
- [`src/components/assistant`](assistant/docs.md) — The AI assistant
- [`src/components/audit`](audit/docs.md) — Audit history
- [`src/components/automations`](automations/docs.md) — Automations
- [`src/components/calendar`](calendar/docs.md) — Calendar parts
- [`src/components/charts`](charts/docs.md) — Charts
- [`src/components/collab`](collab/docs.md) — Collaboration
- [`src/components/comments`](comments/docs.md) — Record comments
- [`src/components/dashboards`](dashboards/docs.md) — Dashboards
- [`src/components/decisions`](decisions/docs.md) — Time and decisions
- [`src/components/developers`](developers/docs.md) — The developer portal
- [`src/components/docs`](docs/docs.md) — The wiki
- [`src/components/documents`](documents/docs.md) — Report documents
- [`src/components/explorer`](explorer/docs.md) — The Data Explorer
- [`src/components/feedback`](feedback/docs.md) — Error details
- [`src/components/files`](files/docs.md) — File preview
- `genui/` — owned elsewhere; see its own files.
- [`src/components/graph`](graph/docs.md) — Force graphs
- [`src/components/health`](health/docs.md) — System health
- [`src/components/icons`](icons/docs.md) — Area icon sets
- [`src/components/insights`](insights/docs.md) — Insights
- [`src/components/kanban`](kanban/docs.md) — Kanban boards
- [`src/components/knowledge`](knowledge/docs.md) — Ask your documents
- [`src/components/layout`](layout/docs.md) — Layout pieces
- [`src/components/listing`](listing/docs.md) — List furniture
- [`src/components/mail`](mail/docs.md) — Mail
- [`src/components/maps`](maps/docs.md) — The world map
- [`src/components/notifications`](notifications/docs.md) — Notifications
- [`src/components/onboarding`](onboarding/docs.md) — Onboarding cards
- [`src/components/planning`](planning/docs.md) — Work planning
- [`src/components/profile`](profile/docs.md) — Profile
- [`src/components/records`](records/docs.md) — Records
- [`src/components/recordsAnalytics`](recordsAnalytics/docs.md) — Records and analytics
- [`src/components/relationships`](relationships/docs.md) — Relationships
- [`src/components/roles`](roles/docs.md) — Roles
- [`src/components/workflows`](workflows/docs.md) — Workflows

## Tests

`AutoRefresh.test.tsx`, `ChartCard.test.tsx`, `CommandPalette.paletteBehaves.test.tsx`, `CommandPalette.test.tsx`, `ExportButton.test.tsx`, `FailureAlert.test.tsx`, `HighlightedText.test.tsx`, `NameModal.test.tsx`, `ProblemPage.test.tsx`, `StatusTag.test.tsx`.

## Entry points and exports

- `AutoRefresh.tsx` — `AutoRefresh`
- `ChartCard.tsx` — `ChartCard`
- `CollapseAllToggle.tsx` — `CollapseAllToggle`
- `EdgeTag.tsx` — `EdgeTag`
- `EmptyState.tsx` — `EmptyState`, `NoResults`
- `ExportButton.tsx` — `ExportButton`
- `FailureAlert.tsx` — `failureKind`, `retryHelps`, `FailureAlert`
- `HighlightedText.tsx` — `HighlightedText`, `split`
- `NameModal.tsx` — `NameModal`
- `NxIcon.tsx` — `NX_ICONS`, `NxIcon`, `NxLogo`
- `PageHeader.tsx` — `PageHeader`
- `PeoplePicker.tsx` — `PeoplePicker`, `MemberPicker`
- `PersonAvatar.tsx` — `PersonAvatar`
- `StatCard.tsx` — `StatCard`
- `StatusTag.tsx` — `statusTone`, `humanStatus`, `StatusTag`

## Neighbours

Uses: [`src/api`](../api/docs.md), [`src/app`](../app/docs.md), [`src/entities`](../entities/docs.md), [`src/hooks`](../hooks/docs.md), [`src/lib`](../lib/docs.md), [`src/settings`](../settings/docs.md), [`src/theme`](../theme/docs.md).

Used by: [`src/app`](../app/docs.md), [`src/app/navigation`](../app/navigation/docs.md), [`src/app/shell`](../app/shell/docs.md), [`src/entities/EntityChrome`](../entities/EntityChrome/docs.md), [`src/entities/detail`](../entities/detail/docs.md), [`src/framework`](../framework/docs.md), [`src/framework/data`](../framework/data/docs.md), [`src/framework/layout`](../framework/layout/docs.md), [`src/pages`](../pages/docs.md), [`src/pages/ActivityPage`](../pages/ActivityPage/docs.md), [`src/pages/ActivityPage/parts`](../pages/ActivityPage/parts/docs.md), [`src/pages/AnalyticsPage`](../pages/AnalyticsPage/docs.md), [`src/pages/AnalyticsPage/parts`](../pages/AnalyticsPage/parts/docs.md), [`src/pages/AnnouncementsPage`](../pages/AnnouncementsPage/docs.md), and 82 more.

Part of [`src`](../docs.md).
