# `src/models`

The SQLAlchemy tables. Importing `src.models` registers every table on
`Base.metadata`; schema creation, the seed and the migrations' autogenerate all
rely on that, so a model no module imports is a table that silently does not
exist. Tables carry no business rules: those live in `src/services`.

Design and rationale: [docs/architecture/backend](../../../docs/architecture/backend/) (per-area pages).

| Path | Tables |
| --- | --- |
| `base.py` | The declarative `Base` and the shared mixins: timestamps, soft delete, free-form metadata. |
| [`identity/`](identity/docs.md) | Users, sessions, roles, groups, organizations, departments, teams, regions, sign-in and security events. |
| [`business/`](business/docs.md) | The core records: tasks, projects, tickets, customers, orders, devices, calendar events. |
| [`work/`](work/docs.md) | Sprints and dependencies, task templates and recurrence, kanban boards. |
| [`decisions/`](decisions/docs.md) | Approvals and change rules, intake forms, SLA policies, time entries and timesheets. |
| [`content/`](content/docs.md) | Files and folders, mail, comments, tags, knowledge collections and the `vector` column type. |
| [`collaboration/`](collaboration/docs.md) | Chat channels and read markers, the wiki. |
| [`personal/`](personal/docs.md) | Dashboards, saved searches and reports, sharing, onboarding progress. |
| [`platform/`](platform/docs.md) | Settings, flags, audit, jobs, alerts, notices, API clients, developer examples, automation graphs. |
| [`records_analytics/`](records_analytics/docs.md) | Contracts, customer health, record links, metric watches. |
| `assistant.py`, `insights.py` | The assistant's conversations, messages, briefs and usage; saved insights. |
| `knowledge.py` | Old path of `content/knowledge.py`, kept as an alias while the assistant still imports it. |
