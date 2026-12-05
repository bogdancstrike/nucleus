# `src/services`

The business rules. Each domain package owns its validation, queries,
permissions beyond the endpoint guard, audit entries and serialisation; the
`api` layer above only adapts HTTP to these calls, and the `seed` reuses them so
the demo data obeys the same rules.

| Domain | What it covers |
| --- | --- |
| [`records/`](records/docs.md) | Reading, writing and versioning records; search, tags, relationships, the explorer, bulk edits, contracts, customer health, maps, favourites. |
| [`work/`](work/docs.md) | Boards, tasks, sprints, the timeline, the calendar, task templates. |
| [`decisions/`](decisions/docs.md) | Approvals, time tracking, SLA policies, intake forms. |
| [`people/`](people/docs.md) | Users, groups, organizations, roles, profiles, the reader's own account and security page. |
| [`analytics/`](analytics/docs.md) | Aggregation, reports, report documents, dashboards and public links, metric watches, insights. |
| [`automation/`](automation/docs.md) | Workflow rules and the node-graph engine that runs them. |
| [`collaboration/`](collaboration/docs.md) | Chat, comments, the wiki, mail, announcements, notifications, presence and live delivery. |
| [`knowledge/`](knowledge/docs.md) | The file manager and question answering over document collections. |
| [`transfer/`](transfer/docs.md) | Exports and imports. |
| [`platform/`](platform/docs.md) | Settings and flags, audit explorer, logs, jobs, health, integrations, API clients, developer portal, onboarding. |
| [`ai/`](ai/docs.md) | The AI usage guard, natural-language filters, the daily brief, tools, page help and the assistant. |

`wiring.py` is the composition root: it plugs features into the extension
points lower modules declare (`core/runtime/events` hooks, the approvals and
analytics-job registries). `services/__init__.py` imports it, so the API, the
seed and the tests all get the same wiring, and a lower module never imports
the feature that answers it.
