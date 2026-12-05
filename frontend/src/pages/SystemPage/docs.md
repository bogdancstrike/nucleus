# `src/pages/SystemPage` — SystemPage

§24 — the dependency snapshot, and what each dependency has been doing.

## Files

| File | What it is |
| --- | --- |
| `healthParts.tsx` | Exports `DependencyTable`, `ErrorPanel`. |
| `HistoryCard.tsx` | What each dependency has been doing over the window. |
| `index.tsx` | §24 — the dependency snapshot, and what each dependency has been doing. |
| `useSystemPage.tsx` | How each window is named on the control. |
| `WindowPicker.tsx` | A named window, or a custom one — never both, or the page could not say which it drew. |

## Entry points and exports

- `index.tsx` — the folder's import: `default (SystemPage)`
- `healthParts.tsx` — `DependencyTable`, `ErrorPanel`
- `HistoryCard.tsx` — `HistoryCard`
- `useSystemPage.tsx` — `PERIOD_LABELS`, `useSystemPage`
- `WindowPicker.tsx` — `WindowPicker`

## Neighbours

Uses: [`src/api`](../../api/docs.md), [`src/commands`](../../commands/docs.md), [`src/components`](../../components/docs.md), [`src/components/health`](../../components/health/docs.md), [`src/lib`](../../lib/docs.md), [`src/theme`](../../theme/docs.md).

Used by: [`src/app/routes`](../../app/routes/docs.md).

Part of [`src/pages`](../docs.md).
