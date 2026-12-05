# `backend/maps`

`endpoint.json` declares the whole HTTP surface: namespaces, request models,
and one entry per endpoint (`api_url`, `request_method`, `operation_name`,
`model_name`, `description`, and `exec_method`: the handler's
`module_name` and `method_name`). QF mounts the API from it; nothing is routed
that is not listed here.

- Verified at boot by `src/api/endpoint_map.py` (a bad handler reference refuses
  to start), and from the shell with `python -m src.api.endpoint_map`.
- Read as data below the API by `src/core/http/endpoint_catalog.py` (the developer
  portal, feature flags) and `src/core/runtime/features/endpoints.py`.
- Every endpoint must belong to a feature flag or `CORE_ENDPOINTS`
  (`tests/test_feature_flags_map_endpoint.py`) and be guarded unless public by design.
