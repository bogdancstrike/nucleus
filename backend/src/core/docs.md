# `src/core`

Infrastructure every domain shares and none owns. `core` imports only
`core`, `models` and `config` (enforced by `tests/test_layering.py`), so a
service can rely on anything here without an import cycle. Code that knows
about one domain belongs in `services`.

## Layout, by concern

| Package | Concern |
| --- | --- |
| [`auth/`](auth/docs.md) | Security: bearer-token verification against Keycloak (JWKS, claims cache), the principal, sessions and fingerprints, API keys, impersonation, the permission catalogue and the endpoint guards. |
| [`http/`](http/docs.md) | The HTTP edge: the error taxonomy and its handlers, correlation ids and CORS, the endpoint map as data, guarded outbound requests. |
| [`utils/`](utils/docs.md) | Small pure helpers: field cleaners and declarative `Schema` validation, the clock, identifier spelling, pagination, lazy package facades, the place lookup. |
| [`data/`](data/docs.md) | Reaching data: engine and `session_scope`, 404-answering lookups, the declarative query layer, rule trees → SQL, the Redis cache, graph analysis. |
| [`files/`](files/docs.md) | Bytes in and out: object storage, exports, spreadsheet imports, rendered documents. |
| [`runtime/`](runtime/docs.md) | How the process runs: background work, extension-point events, startup guards, the request log sink, feature flags and their catalogue. |
| [`audit/`](audit/docs.md) | The audit trail and the activity feed, written from one place. |
| [`sharing/`](sharing/docs.md) | One sharing model for everything a person saves (private, members, organisation). |
| [`llm/`](llm/docs.md) | The one way the backend reaches a language model. |
| [`vocabulary/`](vocabulary/docs.md) | The closed value sets of the domain (statuses, priorities, channels). |

## Old import paths

Nine modules moved in the regrouping are still imported at their old paths
(`src.core.errors`, `clock`, `db`, `pagination`, `facade`, `cleaners`,
`value_cleaners`, `repository`, `background`) by the AI assistant, insights and
widget packages, which are being changed elsewhere. Each old file is a
`sys.modules` alias of the new module, not a copy, so state and monkeypatches are
shared. Delete them once those packages import the new paths.
