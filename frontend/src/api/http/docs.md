# `src/api/http` — HTTP client internals

The two halves of `src/api/client.ts`: what a request carries (the error type, the token provider, impersonation) and how it is sent (correlation id, query string, JSON, downloads). Callers import from `@/api/client`, which re-exports both; this folder is not imported directly.

## Files

| File | What it is |
| --- | --- |
| `request.ts` | Sending a request: the last failure and the sign-out handler, the correlation id, the query string, the JSON round trip, errors turned into `ApiError`, and downloads |
| `session.ts` | What every request carries: the error type, the options, the token provider, impersonation and the handler for a disabled feature |

## Entry points and exports

- `request.ts` — `lastFailure`, `lastFailedCorrelationId`, `onUnauthorized`, `setUnauthorizedHandler`, `newCorrelationId`, `buildQuery`, `request`, `safeParse`…
- `session.ts` — `ApiError`, `onFeatureDisabled`, `setFeatureDisabledHandler`, `tokenProvider`, `setTokenProvider`, `accessToken`, `impersonating`, `setImpersonation`…

## Neighbours

Uses: [`src`](../../docs.md), [`src/lib`](../../lib/docs.md).

Used by: [`src/api`](../docs.md).

Part of [`src/api`](../docs.md).
