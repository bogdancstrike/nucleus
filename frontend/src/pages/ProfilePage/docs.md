# `src/pages/ProfilePage` — ProfilePage

A person's own page, and a colleague's (§40, §41).

## Files

| File | What it is |
| --- | --- |
| `IdentityCard.tsx` | The person: avatar, job, role, team, contact, when they joined, their hours and last sign-in. |
| `index.tsx` | A person's own page, and a colleague's (§40, §41). |
| `OverviewTab.tsx` | The numbers, the charts, and the two digests. |
| `ProfileActions.tsx` | Your own page: edit, preferences, security. |
| `profilePanels.ts` | Monday first, because that is how every other calendar here is drawn. |
| `useProfilePage.ts` | Whose profile, the tab and edit drawer in the address, the profile, and their activity trail. |

## Entry points and exports

- `index.tsx` — the folder's import: `TABS`, `WEEKDAYS`, `heatmapPanel`, `tabFrom`, `throughputPanel`, `whereTheySit`, `default (ProfilePage)`
- `IdentityCard.tsx` — `IdentityCard`
- `OverviewTab.tsx` — `OverviewTab`, `ProfileHeatmap`
- `ProfileActions.tsx` — `ProfileActions`
- `profilePanels.ts` — `WEEKDAYS`, `TABS`, `tabFrom`, `heatmapPanel`, `throughputPanel`, `touchesPanel`, `whereTheySit`
- `useProfilePage.ts` — `useProfilePage`

## Neighbours

Uses: [`src/api`](../../api/docs.md), [`src/app`](../../app/docs.md), [`src/auth`](../../auth/docs.md), [`src/commands`](../../commands/docs.md), [`src/components`](../../components/docs.md), [`src/components/profile`](../../components/profile/docs.md), [`src/components/profile/ProfileTabs`](../../components/profile/ProfileTabs/docs.md), [`src/lib`](../../lib/docs.md).

Used by: [`src/app/routes`](../../app/routes/docs.md).

Part of [`src/pages`](../docs.md).
