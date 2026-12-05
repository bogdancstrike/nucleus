# src/framework — the page framework

The pieces every page is built from, behind one import (`index.ts`):

```ts
import { PermissionRequired, QueryBoundary, PageScaffold, DataTable, useTableState } from "@/framework";
```

Each one is demonstrated live, with its code, at **/showcase/components → Framework**.
For the overall frontend architecture, see [docs/architecture/frontend.md](../../../docs/architecture/frontend.md).

## Access — `access/`

| Piece | What it does |
| --- | --- |
| `useCan(perms, "any" \| "all")` | Whether the reader holds a permission, any of several, or all of them. An empty list is allowed. |
| `useRole(roles)` | Whether the reader's role code is one of `roles` (case-insensitive). Prefer permissions; use roles for screens that are about the role. |
| `useFeatureOn(flags)` | Whether every flag named is on for this reader (§27). |
| `useAccess(requirement)` | All three at once, with the reason for a refusal: `feature`, then `role`, then `permission` (with the missing codes). |
| `<RoleRequired roles>`, `<PermissionRequired permissions match>`, `<FeatureRequired features>` | Children for readers who qualify, `fallback` (nothing by default) for those who do not. While the profile loads they draw `loading` (nothing by default), so an allowed reader never sees a refusal flash. |
| `<Gate …requirement>` | The general gate, for a control that needs two requirements at once. |
| `<RouteGuard …requirement>` | A route element: the outlet (or its children) when allowed, otherwise the platform's problem page — "switched off" for a flag, "forbidden" listing the missing permission. The shell already guards routes that have a navigation entry; use this for detail pages, builders and second views. |

## Data — `data/`

- **`QueryBoundary`** — a TanStack query's four states: skeleton → failure with Retry (only where retrying can help) → empty state → `children(data)`. A failed *refresh* keeps the answer on screen with the failure above it. Emptiness defaults to `[]` or `{items: []}`; pass `isEmpty`, or `empty={false}` to draw the content anyway.
- **`ConfirmAction`** — a button that asks (Popconfirm), stays busy until the promise settles (no double submit), and toasts success or the server's reason. `danger` makes the confirm button red too; `skipConfirm` acts at once.
- **`DataTable` + `useTableState`** — a server-paged, server-sorted table (`sorter: true` columns report their `key`/`dataIndex`), cards on a phone (`ResponsiveTable`), row height following the reader's density, nothing-yet vs nothing-matches empty states, and the failure-keeps-rows rule. `useTableState` keeps page, size, sort and order in the address; a new sort or size returns to page one; defaults are left out of the URL; `prefix` separates two tables on one page.

## State in the address — `state/`

`useUrlParam(key, { fallback, allowed, place })` is one value (a tab, a filter) kept in the URL: unknown values read as the fallback, writing the fallback removes the key, a `place` pushes history (so Back returns to it) and anything else replaces. `useUrlParams()` sets several keys at once. `useUrlState` and `useUrlOverlay` are re-exported from `src/hooks`.

## Layout and forms

- **`PageScaffold`** (`layout/`) — `PageHeader` + toolbar (`ListBar` with the free-text search and filters) + an optional banner + the body in the glass `ListPanel` (`body="table"`, which fills the window on a desk and scrolls under a sticky header) or as-is (`body="plain"`).
- **`FormDrawer`** (`forms/`) — a form in a drawer: initial values reapplied on each open, a discard guard on every way out (`useDiscardGuard`), a busy Save, a server `400 {details: {field}}` placed on the field it names (`placeServerFieldError`) and any other failure as a toast, and a silent close after a successful save.

## Display — `display/`

`formatMoney(value, currency, { compact })`, `<Money>` (with the exact amount on hover when compact), `<NumberValue percent digits>` and `<DateValue mode="date" | "datetime" | "relative">`, all in the reader's number and date settings (`lib/formats`). A dash stands for no value.

## Re-exports

`PageHeader`, `EmptyState`, `NoResults`, `FailureAlert`, `StatusTag`, `ListBar`, `ListPanel` and `ResponsiveTable` come from the same import, so a page has one place to look.

## Invariants

- Every file here has a test beside it covering each branch; the folder stays at or above 90% coverage.
- Gates never decide before the profile has loaded.
- Nothing here fetches on its own: queries and mutations belong to the page; the framework draws their states.
