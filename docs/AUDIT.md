# Audit log

A running review of what lands on `master`: correctness, security, standards,
docs and the facts they claim. One row per finding, newest session first.

Severity: **high** (security or data loss), **medium** (a real bug or a false
claim someone would act on), **low** (standards, stale wording).
Status: **fixed** (by the audit, commit named), **reported** (for the owning
agent), **won't fix** (with the reason).

## 2026-12-05 — commits since 2026-12-03

| Commit | Finding | Where | Sev. | Status |
| --- | --- | --- | --- | --- |
| c7610f4 / 558fd66 | A `table` node's rows were passed through `parseNode` raw, so a row `href` reached `DataTable`'s `<Link>` unchecked: a model-written (OpenUI `Table`) or saved insight could link `javascript:` or another origin. Every other node cleaned its links with `isAppPath`. | `frontend/src/components/insights/spec.ts:64` | high | fixed 9cfdd77 |
| 9928b31 | Autocompact's summarising model call wrote no `ai_usage` row: it bypassed the per-minute limit (`guard` counts rows) and the usage totals, although `usage.py` promises one row per model call. | `backend/src/services/ai/assistant/harness.py:124` | medium | fixed 261149e |
| a14124f / ee2a60f | The maintenance page's reconnect ping had no timeout. A proxy that accepted and never answered left `busy` set for good: no more checks, no reload. | `frontend/src/components/ProblemPage/useReconnect.ts:28` | medium | fixed 8607893 |
| (older) | `core.auth.__all__` listed `"annotations"`, the `__future__` import. A new test checks every package's `__all__`, written out or built by a lazy facade (2,667 names), resolves. | `backend/src/core/auth/__init__.py:35`, `backend/tests/test_public_names.py` | low | fixed 580e136 |
| 9928b31 | `harness.py` landed at 158 lines with no ratchet entry, so `test_structure` failed on `master` until the backend agent added it (518914d). New modules should be ≤150 lines, not ratcheted. | `backend/src/services/ai/assistant/harness.py` | low | reported (backend/lead) |
| splits (5585410…72320ee) | Docs still named the flat `services/*.py` layout and functions renamed in the splits: `services/explorer.py`, `services/dashboards.py`, `MAPPABLE` in `services/maps.py`, `core/auth._touch_session`, `_sync_user`, `customer_health/reads.portfolio`, `services/ai.guard`, `core/errors.database_unavailable`, `tests/test_exports.py`, `tests/test_security.py`, … (32 references in README, RBAC, features, testing/* and architecture/backend/*). | README.md, docs/** | medium | fixed (docs commit below) |
| efd81e8 | TODO said "36 components wrapping the insight renderers, plus Places / Map / Gallery"; 36 *includes* those three (33 + 3). | `docs/TODO.md:200` | low | fixed |
| feb0394 | Fact-checked: "33-component library" was 33 at the time (2 layout + 5 scalars + 13 charts + 5 rankings + 4 lists + 4 prose), 36 after efd81e8; "a test keeps the backend's copy identical" is true (`genui/prompt.test.ts`). Insight registry "Thirty-four" kinds is true. | — | — | verified |
| 20bb70b | Fact-checked the framework's "≥90% coverage": 99.4% statements, 93.5% branches. "Every file has a test beside it": `access/*` share one test and `useTableState.ts` is tested through `DataTable.test.tsx` — the wording overstates, the coverage holds. | `frontend/src/framework/docs.md` | low | reported (frontend) |
| — | `docs.md` is missing from 141/141 backend packages and 229/230 frontend folders (only `src/framework` has one). Tracked in TODO as an open task for both agents. | backend/src, frontend/src | low | reported (tracked) |
| 9928b31 | Autocompact stores a `role="summary"` message and the harness docstring says "the thread still shows them, under a divider", but the client knows only `user` / `assistant` (`api/assistant.ts:35`), and `MessageBubble` draws anything not `user` as an assistant answer. Autocompact is on by default, so a long chat grows a bulleted bot bubble mid-thread. `message_count` also skips the summary row (`prompting.py:97/110` count before `compact`). | `frontend/src/api/assistant.ts:35`, `frontend/src/components/assistant/chat/MessageBubble.tsx:46`, `backend/src/services/ai/assistant/harness.py:12-17` | medium | reported (lead: assistant settings UI) |
| feb0394 | `plainText` said it was also "for the history sent back"; it is used only for Copy, and the model's history keeps the blocks. | `frontend/src/components/genui/segments.ts:25` | low | fixed |
| — | Audit process: commit 261149e also carried two renames another agent had staged (`PlaceMap.tsx`, `OnboardingPage/index.tsx`) because a bare `git commit` takes the whole index. Content was unchanged and later commits built on it; audit commits now use `git commit -- <paths>`. | — | low | noted |
