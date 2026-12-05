# `src/components/developers` — The developer portal

The API reference, try-it console and usage views (§31), with the code block and the request snippets generated from an endpoint.

## Files

| File | What it is |
| --- | --- |
| `ApiConsole.tsx` | The try-it console (§31): pick an endpoint, fill its parameters and body, send it with your own session or an API client's key, and read the answer — status, time, headers and body. |
| `ApiReferenceView.tsx` | The API reference (§31): every mapped endpoint, grouped and searchable, each with who may call it, its parameters, request snippets and — when one has been captured — the real response and its inferred schema. |
| `ApiUsageView.tsx` | API usage per client (§31): requests and errors per day, p50/p95 latency, the busiest routes and the spread of status codes — computed by the server from every keyed request. |
| `CodeBlock.tsx` | A block of code with a copy button — and, given several, a language switch. |
| `snippets.ts` | Request snippets for the API reference and SDK page (§31) — curl, JavaScript, Python — generated from an endpoint rather than written per page, so every route gets them and none can drift from its path. |

## Entry points and exports

- `ApiConsole.tsx` — `send`, `ApiConsole`
- `ApiReferenceView.tsx` — `MethodTag`, `ApiReferenceView`
- `ApiUsageView.tsx` — `trafficOption`, `latencyOption`, `ApiUsageView`
- `CodeBlock.tsx` — `CodeBlock`
- `snippets.ts` — `fillPath`, `sampleBody`, `snippet`, `pythonLiteral`, `SDK_CLIENTS`, `matches`, `METHOD_TONE`

## Neighbours

Uses: [`src`](../../docs.md), [`src/api`](../../api/docs.md), [`src/components`](../docs.md), [`src/lib`](../../lib/docs.md), [`src/theme`](../../theme/docs.md).

Used by: [`src/pages`](../../pages/docs.md).

Part of [`src/components`](../docs.md).
