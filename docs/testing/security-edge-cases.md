# Edge cases and security quick-pass

`backend/tests/chaos/test_api_edges.py` (87 cases, run by `make test-chaos`),
plus a manual probe of the live API with every seeded persona. The rule: odd or
hostile input is a **4xx with the error envelope**, never a 500 and never a
slow query. Somebody else's private thing, asked for by id, is a 404 or 403,
never the thing.

## Found and fixed

| bug | before | after | where |
|---|---|---|---|
| NUL byte in a search term (`a\u0000b`) | 500 (psycopg2 refuses NUL) | 400 `validation_error`, without echoing the statement | `backend/src/core/http/errors.py` (`database_rejected_input`), which covers every text input, not just search |
| comment on a record that does not exist (`00000000-…`, a deleted ticket) | **201**: an orphan comment stored | 404 | `backend/src/services/collaboration/comments/access.py` (`_require_record`) |
| two saves of the same version (`expected_updated_at`) | both succeeded when within 1 s of each other, or when simultaneous: the second silently overwrote the first | the row is locked (`SELECT … FOR UPDATE OF`) and versions must match to 1 ms; exactly one of four simultaneous saves wins, the rest get 409 `conflict` | `backend/src/services/records/writes/` |
| database out of range values (`DataError`) | 500 | 400 | `backend/src/core/http/errors.py` |

## Checked and fine

**Pagination.** `page_size` 0, −1, 201, 100000, `page=abc` / `1e9`, `order=sideways`
→ 400 on every list. `page=-5` is clamped to 1; `page=999999999999` returns an
empty page quickly; an unknown or SQL-ish `sort` falls back to the default
order (whitelisted, never interpolated). Max page size is 200 everywhere.

**Rule trees and filters** (explorer and anything compiling `core/data/rules`).
Nesting is limited to 12 (13 → 400; 900 levels → 400 in 90 ms, no recursion
error). 200 rules at most (500 → 400). Unknown field, unknown operator, a
non-date for a date, a non-number for a number, `children1` of the wrong type
→ 400 with a message naming the problem. Filters with SQL-ish values
(`OPEN' OR 1=1--`), NoSQL-ish objects (`{"$ne": 1}`) and unknown keys are bound
parameters or ignored, never executed. `columns: ["password"]` → 400. Bodies
that are not a JSON object (`[1,2,3]`, `"string"`, invalid JSON, 5000 `{`) → 400.

**Text.** SQL-ish strings, `%`/`_`/`\` wildcards, RTL, emoji and CJK search
and round-trip intact (kanban board name test). Search terms over 500
characters → 400; URLs over gunicorn's request-line limit are refused by
gunicorn (400).

**Uploads.** Upload tickets refuse over 512 MB (`MAX_UPLOAD`), refused
extensions (`.exe`), empty names and negative sizes. The stored object key is
generated server-side; a name like `../../etc/passwd` is only display metadata,
and `core/files/storage.key_for` rejects `..` segments as a second line of defence.

**Permissions across personas (IDOR)**, probed live as `user` against admin's
private kanban board, dashboard, saved search, report, notification, mail
thread, session and files: read, update, delete, transfer and run → **404 or
403 every time**. Admin surfaces (`/admin/audit`, `/admin/logs`, roles,
settings, log prune, user edit, impersonate) → 403. `X-Impersonate-User` from a
non-admin is ignored. By design and not a leak: `user` (VIEWER) holds
`users.view` and `files.view`, so the user directory and the organisation's
files are readable.

**Rate limits.** AI: `LLM_RATE_PER_MINUTE` per person (services/ai.guard → 429),
`LLM_MAX_CONCURRENCY` per worker (→ 503 busy). Sign-in: Keycloak's brute-force
protection (realm setting), which is why the load test signs each persona in
once. There is no general per-user API rate limit on bearer-token traffic; the
`api_clients.rate_limit_per_minute` column describes machine clients and is
not enforced on browser sessions. Noted as a gap, not changed.

## Audit 2026-12-04: authorization, SSRF, uploads, links

A second pass — code review of every service that loads a row by id, plus
live probes with the five personas. Each fix has a regression test (named).

| bug | before | after | test |
|---|---|---|---|
| a manager could become an administrator | `users.manage` put anyone in any group (gaining its grants), gave any role, suspended the admin; `api.manage` rotated anybody's API client, minting a key that acts as its owner | membership of a group and a role are given only by whoever holds what they grant (or `roles.manage`); nobody changes a person ranked above them; API clients are changed by their owner or an admin; the `X-Impersonate-User` header applies the rank and status rules | `test_privilege_escalation.py` |
| record timeline read the audit ledger | `records.view` read any `resource_type` (users' role changes, API clients, sessions, private dashboards) | without `audit.view`: datasets by their permission, users for account managers and the person, cards/events when visible; thread neighbours filtered too | `test_audit_timeline_access.py` |
| activity feed / dashboard strip | showed every audited change to every reader | readers without `audit.view` see the business records they can open | `test_activity_visibility.py` |
| approval rules bypassed | grid save, selection bulk edit and version restore applied changes a rule holds; `records.bulk` was never checked | all three ask the rule; selection bulk needs `records.bulk` | `test_approvals.py`, `test_bulk_cases_every.py` |
| automation webhook SSRF | any URL, including `127.0.0.1`, `169.254.169.254`, `redis:6379`; the run drawer echoed which ports answered | public addresses only, at save and at send, pinned to the checked address (`core/http/outbound`, `OUTBOUND_ALLOW_PRIVATE` to opt out) | `test_outbound.py`, `test_workflows_validation_edges.py` |
| webhook trigger token | shown to every `automations.manage` holder; it fires the rule as its author | shown to whoever may edit the rule | `test_automation_graph_api_create.py` |
| uploaded HTML/SVG rendered | presigned GET served the stored type `inline` | only plain images, PDF, text, media are shown in place; everything else is an octet-stream attachment (MinIO and the local blob, which also sends `nosniff`) | `test_storage.py` |
| upload size not enforced | the presigned PUT has no length condition; confirm stored whatever arrived | confirm refuses (and deletes) bytes over the declared size or 512 MB; only the uploader finishes an upload | `test_files.py` |
| `X-Forwarded-For` trusted from the caller | rate limits (share-link unlock, public forms) reset by inventing addresses; session/API-usage IPs spoofable | `core.auth.sessions.client_address`: the entry `TRUSTED_PROXY_HOPS` from the right, only behind a private-network peer; unlock also limited per link | `test_privilege_escalation.py`, `test_dashboard_links.py` |
| form challenge replay | a solved challenge was good until it expired | one accepted submission per challenge (nonce, spent in Redis) | `test_intake_forms.py` |
| stored `javascript:` links | announcement links and avatars accepted any text | in-app path or http(s) (avatars: also `data:image/`) | `test_safe_links.py` |
| sharing without `searches.share` | `member_ids` on a "PRIVATE" dashboard/report/insight shared it | adding members needs the share permission | `test_privilege_escalation.py` |
| other details | viewers saw everyone's sessions/sign-ins; a private-channel mention notified outsiders with the message; organisers set invitees' RSVPs; suspended owners' share links kept working; share/webhook tokens in request logs; live sockets outlived token expiry and sign-out; the default `SECRET_KEY` was accepted in any environment; no request-body limit; `NaN`/`1e400` in a body was a 500 | all fixed | `test_privilege_escalation.py`, `test_chat_needs_bearer.py`, `test_calendar_validation.py`, `test_dashboard_links.py`, `test_logsink_redaction.py`, `test_websocket_expiry.py`, `test_startup_safety.py` |

Configuration added: `TRUSTED_PROXY_HOPS` (1), `OUTBOUND_ALLOW_PRIVATE`
(false), `MAX_REQUEST_MB` (`MAX_UPLOAD_MB + 1`). Outside
`local/dev/development/test/load/ci` the API refuses to start with the
published or a short `SECRET_KEY`.

Second round, same day: every handler reads its body through
`core.auth.optional_json_object` / `json_body`, so malformed JSON, a non-object
or a form-encoded body is a 400 everywhere (it was "no body" and a 200 on
kanban, calendar, announcements, workflows, groups, organisations,
integrations, mail and onboarding), and kanban refuses wrong-typed names,
flags and story points (`test_strict_bodies.py`). `/health/status` names the
host, pid and Python version only to an administrator, and a 404 no longer
suggests route templates (`RESTX_ERROR_404_HELP`). Outbound webhooks are
signed when `integrations.webhook_signing_key` is set — see
`docs/architecture/backend/modules/core-outbound.md`.

Known and left: request-log rows written before the redaction still hold
tokens (rotate share links that matter); `jobs.view` shows every job's payload;
form submissions (with submitter e-mails) are readable with `records.view`;
any `docs.edit` holder may delete any wiki page; no general per-user API rate
limit.

## Not done here

* No fuzzing of every write endpoint. The probe covered explorer, search,
  files, comments, kanban, exports, records and calendar; the rest share
  `auth.json_body` and the same validators.
* Pre-existing, not fixed: `tests/test_report_documents.py::test_a_chart_block_asking_for_numbers_alone_gets_no_picture`
  needs PostgreSQL but has no `database` marker, so `make test-backend` (no DB)
  fails it on master.
