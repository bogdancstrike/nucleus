# `src/pages/SecurityPage` — SecurityPage

`/settings/security` — your own sessions, sign-ins and warnings (§41).

## Files

| File | What it is |
| --- | --- |
| `EventsCard.tsx` | What the platform noticed about the account. |
| `historyColumns.tsx` | Who signed in, or tried to, and from where. |
| `index.tsx` | `/settings/security` — your own sessions, sign-ins and warnings (§41). |
| `SecurityActions.tsx` | Refresh, and sign out every other device. |
| `securityCopy.ts` | The sentence the page opens with. |
| `sessionColumns.tsx` | The device, where from, its state and when it was last seen. |
| `SessionsCard.tsx` | Every session on the account, this one marked. |
| `SignInsCard.tsx` | The account's sign-ins, with a filter for the failures. |
| `useSecurityPage.ts` | The overview, sessions, sign-ins and events, and what the reader can do about them. |

## Entry points and exports

- `index.tsx` — the folder's import: `headline`, `headlineTone`, `sessionSituation`, `sessionTone`, `severityTone`, `default (SecurityPage)`
- `EventsCard.tsx` — `EventsCard`
- `historyColumns.tsx` — `signInColumns`, `eventColumns`
- `SecurityActions.tsx` — `SecurityActions`
- `securityCopy.ts` — `headline`, `headlineTone`, `sessionSituation`, `sessionTone`, `severityTone`, `STATE_LABELS`
- `sessionColumns.tsx` — `sessionColumns`
- `SessionsCard.tsx` — `SessionsCard`
- `SignInsCard.tsx` — `SignInsCard`
- `useSecurityPage.ts` — `useSecurityPage`

## Neighbours

Uses: [`src/api`](../../api/docs.md), [`src/commands`](../../commands/docs.md), [`src/components`](../../components/docs.md), [`src/components/layout`](../../components/layout/docs.md), [`src/framework`](../../framework/docs.md), [`src/lib`](../../lib/docs.md).

Used by: [`src/app/routes`](../../app/routes/docs.md).

Part of [`src/pages`](../docs.md).
