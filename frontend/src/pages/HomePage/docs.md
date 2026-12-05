# `src/pages/HomePage` — HomePage

`/home` — where a person arrives (§40, §20).

## Files

| File | What it is |
| --- | --- |
| `homeCopy.tsx` | The home page's words and rules: the greeting, what is waiting, the shortcuts, the day in a word. |
| `index.tsx` | `/home` — where a person arrives (§40, §20). |
| `useHomePage.ts` | Everything the home page reads, and what it derives from it. |

## Folders

- [`src/pages/HomePage/parts`](parts/docs.md) — Home page cards

## Entry points and exports

- `index.tsx` — the folder's import: `default (HomePage)`
- `homeCopy.tsx` — `greeting`, `whatIsWaiting`, `SHORTCUTS`, `longDate`, `dayInAWord`
- `useHomePage.ts` — `useHomePage`

## Neighbours

Uses: [`src/api`](../../api/docs.md), [`src/auth`](../../auth/docs.md), [`src/commands`](../../commands/docs.md), [`src/components`](../../components/docs.md), [`src/components/assistant`](../../components/assistant/docs.md), [`src/components/onboarding`](../../components/onboarding/docs.md), [`src/lib`](../../lib/docs.md), [`src/settings`](../../settings/docs.md).

Used by: [`src/app/routes`](../../app/routes/docs.md).

Part of [`src/pages`](../docs.md).
