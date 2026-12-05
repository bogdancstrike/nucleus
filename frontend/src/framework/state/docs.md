# `src/framework/state` — State in the address

`useUrlParam` and friends: page state kept in the URL so Back and links work.

## Files

| File | What it is |
| --- | --- |
| `useUrlParam.ts` | The value when the address has none; writing it removes the key, so the default leaves a clean address. |

## Tests

`useUrlParam.test.tsx`.

## Entry points and exports

- `useUrlParam.ts` — `applyParamChanges`, `useUrlState`, `useUrlOverlay`, `useUrlParam`, `useUrlParams`

## Neighbours

Uses: [`src/hooks`](../../hooks/docs.md).

Used by: [`src/framework`](../docs.md).

Part of [`src/framework`](../docs.md).
