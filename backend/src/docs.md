# `src/`

The application code, in layers that import downward only (enforced by
`tests/test_layering.py`):

```
api  ──▶  services  ──▶  core, models, config
seed ──▶  services, core, models, config
```

| Package | Role |
| --- | --- |
| [`api/`](api/docs.md) | HTTP adapters. One module per resource, mounted from `maps/endpoint.json`; reads the request, calls a service, shapes the answer. No queries. |
| [`services/`](services/docs.md) | The business rules, by domain (records, work, decisions, people, analytics, automation, collaboration, knowledge, transfer, platform, ai). |
| [`core/`](core/docs.md) | Infrastructure every domain shares: auth, the HTTP edge, data access, files, runtime, helpers, audit, sharing, LLM access, vocabularies. Knows nothing about any one domain. |
| [`models/`](models/docs.md) | SQLAlchemy tables. Importing `src.models` registers all of them on one metadata. |
| [`seed/`](seed/docs.md) | The deterministic demo dataset and the repairs that keep an existing database current. |
| [`config/`](config/docs.md) | Settings read once from the environment. |
| `bootstrap.py` | Assembles the process: verifies the endpoint map, installs hooks and error handlers. |

Packages split into many modules keep one import path through lazy facades
(`src/core/utils/facade.py`): `from src.services.work import kanban; kanban.move_card(...)`.
