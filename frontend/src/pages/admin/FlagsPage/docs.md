# `src/pages/admin/FlagsPage` — FlagsPage

`/admin/flags` — feature flags (§27, §20).

## Files

| File | What it is |
| --- | --- |
| `ControlsList.tsx` | What a flag controls, as lists — used in the confirmation and the drawer. |
| `flagColumns.tsx` | Columns a phone leaves out; the reach moves under the flag's name there. |
| `FlagDrawer.tsx` | Rollout and targeting, what the flag controls, and its history. |
| `FlagGroups.tsx` | One card per product area, each with its flags' table. |
| `FlagHistory.tsx` | Who changed the flag, when, and which fields. |
| `flagReach.ts` | What a flag's reach adds up to, in words. |
| `FlagToolbar.tsx` | How many flags are on, and how many are rolling out. |
| `index.tsx` | `/admin/flags` — feature flags (§27, §20). |
| `NewFlagModal.tsx` | Create a flag; it arrives off and reaching nobody. |
| `TargetingForm.tsx` | The rollout share and the roles, groups and organizations that always have the flag. |
| `TurnOffModal.tsx` | Turning off a flag that gates something: the blast radius, before it happens. |
| `useFlagsPage.ts` | The flags, the filters and preview in the address, and the writes on a flag. |

## Entry points and exports

- `index.tsx` — the folder's import: `ControlsList`, `blastRadius`, `reachOf`, `default (FlagsPage)`
- `ControlsList.tsx` — `ControlsList`
- `flagColumns.tsx` — `flagColumns`
- `FlagDrawer.tsx` — `FlagDrawer`
- `FlagGroups.tsx` — `FlagGroups`
- `FlagHistory.tsx` — `FlagHistory`
- `flagReach.ts` — `reachOf`, `blastRadius`, `groupedFlags`
- `FlagToolbar.tsx` — `FlagCounts`, `FlagControls`, `PreviewSummary`
- `NewFlagModal.tsx` — `NewFlagModal`
- `TargetingForm.tsx` — `TargetingForm`
- `TurnOffModal.tsx` — `TurnOffModal`
- `useFlagsPage.ts` — `useFlagsPage`

## Neighbours

Uses: [`src/api`](../../../api/docs.md), [`src/app`](../../../app/docs.md), [`src/commands`](../../../commands/docs.md), [`src/components`](../../../components/docs.md), [`src/components/listing`](../../../components/listing/docs.md), [`src/hooks`](../../../hooks/docs.md), [`src/lib`](../../../lib/docs.md), [`src/styles`](../../../styles/docs.md).

Used by: [`src/app/routes`](../../../app/routes/docs.md).

Part of [`src/pages/admin`](../docs.md).
