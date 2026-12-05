# `src/api`

The HTTP layer. Every endpoint is declared in [`maps/endpoint.json`](../../maps/docs.md)
(URL, method, request model, handler); QF mounts the handler named there. A
handler module adapts HTTP to one service call and nothing more: it may not
query the database (enforced by `tests/test_layering.py`), and every handler
carries a permission guard unless it is public by design (`knowledge/signed_blobs`).

## Shape of a handler

```python
@requires("records.view")
@endpoint
def item(call: Call, resource_type: str = "", record_id: str = ""):
    with session_scope() as session:
        if call.method == "PUT":
            return writes.update(session, resource_type, record_id, call.body, principal=me()), 200
        return service.detail(session, resource_type, record_id, principal=me()), 200
```

`@endpoint` (`handler.py`) turns QF's `fn(app=, operation=, request=, **path)`
calling convention into a `Call` (verb, query args, strict JSON body, caller)
plus the path parameters by name; `@requires` comes from `src/core/auth/guards.py`
and answers 401/403 before the handler runs. The service enforces any narrower
permission a write needs.

## Contents

| Path | Role |
| --- | --- |
| `handler.py` | The `@endpoint` adapter and the `Call` object. |
| `endpoint_map.py` | Verifies the map at boot (`python -m src.api.endpoint_map` checks it from the shell). |
| `endpoint_routes.py` | Reads the map: namespaces and declared routes. |
| `records/`, `work/`, `decisions/`, `people/`, `analytics/`, `automation/`, `collaboration/`, `knowledge/`, `transfer/`, `platform/`, `ai/` | Handlers per domain, mirroring `src/services/<domain>`. |
