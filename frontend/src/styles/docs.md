# `src/styles` — Stylesheets

`index.css` is the one entry imported by `main.tsx`: the global rules, the glass skin, then the area sheets needed on first paint. Other area sheets (`assistant.css`, `insights.css`, `onboarding.css`…) are imported by the lazy modules that use their class prefix, which `src/test/stylesheets.test.ts` enforces.

## Files

| File | What it is |
| --- | --- |
| `admin.css` | Glass design — admin pages. |
| `assistant.css` | The AI assistant (§41–46): chat, rail, launcher, brief, described filters, page help. |
| `collab.css` | Collaboration (§47–49): chat, record threads, the wiki and meeting notes. |
| `decisions.css` | Time & decisions — time tracking, the approvals inbox, SLA policies and intake forms. |
| `developers.css` | Developer portal (§31) — prefix nx-dev. |
| `docs.css` | The wiki and meeting notes (§48–49) |
| `find.css` | Glass design — find pages. |
| `flags.css` | Feature flags (/admin/flags) — grouped tables, the blast-radius list, history. |
| `graph.css` | The graph workbench: toolbar, stage, settings, legend chips, node card, and picked, pinned and hover states on the picture |
| `genui.css` | Generated UI inside assistant answers (OpenUI blocks drawn with the insight registry) |
| `glass.css` | The glass design (formerly `src/glass.css`): the ground, the frosted shell and the global antd skin. |
| `global.css` | The global stylesheet (formerly `src/index.css`): base rules, page furniture and the pages that predate per-feature sheets. |
| `index.css` | The application's one stylesheet entry, imported by `main.tsx`. |
| `insights.css` | Insights (§43): the ask box, the gallery, and the registry's components. |
| `knowledge.css` | Ask your documents (§44) and the shared bits of the AI pages. |
| `maintenance.css` | The maintenance-page preview (/admin/maintenance) |
| `onboarding.css` | Onboarding (§38) — prefix nx-ob. |
| `overview.css` | Glass design — overview pages. |
| `planning.css` | Work planning (§18): timeline, sprints, backlog, task planning  Prefix: nx-pl. |
| `problems.css` | Problem pages (§34) — copy on the left, an illustration on the right. |
| `records-analytics.css` | Records & analytics (§12 health, §13 contracts, §17 versions, §18 grid, §22 alerts, §25 public links) |
| `records.css` | Glass design — records pages (Work & Records workstream) |
| `workflows.css` | Visual workflow builder (§49) — prefix nx-wf. |

## Folders

- [`src/styles/admin`](admin/docs.md) — admin.css parts
- [`src/styles/assistant`](assistant/docs.md) — assistant.css parts
- [`src/styles/decisions`](decisions/docs.md) — decisions.css parts
- [`src/styles/find`](find/docs.md) — find.css parts
- [`src/styles/glass`](glass/docs.md) — The glass skin
- [`src/styles/global`](global/docs.md) — The global stylesheet
- [`src/styles/insights`](insights/docs.md) — insights.css parts
- [`src/styles/knowledge`](knowledge/docs.md) — knowledge.css parts
- [`src/styles/overview`](overview/docs.md) — overview.css parts
- [`src/styles/records`](records/docs.md) — records.css parts

## Neighbours


Used by: [`src`](../docs.md), [`src/components/assistant`](../components/assistant/docs.md), [`src/components/comments`](../components/comments/docs.md), [`src/components/dashboards/widgets/ai`](../components/dashboards/widgets/ai/docs.md), [`src/components/decisions`](../components/decisions/docs.md), [`src/components/docs`](../components/docs/docs.md), [`src/components/genui`](../components/genui/docs.md), [`src/components/insights`](../components/insights/docs.md), [`src/components/insights/nodes`](../components/insights/nodes/docs.md), [`src/components/knowledge`](../components/knowledge/docs.md), [`src/components/onboarding`](../components/onboarding/docs.md), [`src/components/planning`](../components/planning/docs.md), [`src/components/recordsAnalytics`](../components/recordsAnalytics/docs.md), [`src/components/recordsAnalytics/ContractForm`](../components/recordsAnalytics/ContractForm/docs.md), and 28 more.

Part of [`src`](../docs.md).
