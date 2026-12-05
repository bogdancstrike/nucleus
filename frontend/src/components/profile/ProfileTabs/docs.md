# `src/components/profile/ProfileTabs` — ProfileTabs

The three tabs of a profile, each answering its own question (§41):

## Files

| File | What it is |
| --- | --- |
| `AccessTab.tsx` | `records.update` → area "records", verb "update". |
| `activityDays.ts` | Entries per day over the last 14 days, oldest first — the strip above the trail. |
| `ActivityTab.tsx` | "When they work", already built by the page. |
| `Highlights.tsx` | The last few things they did, from the profile payload itself. |
| `index.ts` | The three tabs of a profile, each answering its own question (§41): - **Overview** — who this is and what they hold: where they sit, who they report to, their groups, and what they did most recently. |
| `WhoCard.tsx` | Where they sit and how they are set up — the facts the header leaves out. |

## Entry points and exports

- `index.ts` — the folder's import: `ProfileAccessTab`, `ProfileActivityTab`, `Highlights`, `WhoCard`
- `AccessTab.tsx` — `ProfileAccessTab`
- `activityDays.ts` — `dayKey`, `dayHeading`, `perDay`
- `ActivityTab.tsx` — `ProfileActivityTab`
- `Highlights.tsx` — `Highlights`
- `WhoCard.tsx` — `WhoCard`

## Neighbours

Uses: [`src/api`](../../../api/docs.md), [`src/components`](../../docs.md), [`src/lib`](../../../lib/docs.md).

Used by: [`src/pages/ProfilePage`](../../../pages/ProfilePage/docs.md).

Part of [`src/components/profile`](../docs.md).
