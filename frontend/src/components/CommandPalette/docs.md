# `src/components/CommandPalette` — CommandPalette

The command palette (§31) — fast search and fast actions, on `cmdk`.

## Files

| File | What it is |
| --- | --- |
| `CommandTrigger.tsx` | The sidebar trigger, under the logo (§31). |
| `index.tsx` | The command palette (§31) — fast search and fast actions, on `cmdk`. |
| `palette.ts` | Where selecting a record goes. |
| `paletteEntries.tsx` | What a row draws and does. |
| `paletteHooks.tsx` | Matching records, from the server, while the palette is open. |

## Entry points and exports

- `index.tsx` — the folder's import: `CommandTrigger`, `isMacPlatform`, `recordAddress`, `CommandPalette`
- `CommandTrigger.tsx` — `CommandTrigger`
- `palette.ts` — `MIN_RECORD_TERM`, `recordAddress`, `isMacPlatform`, `GROUP_ORDER`, `rankEntries`, `firstValue`
- `paletteEntries.tsx` — `usePaletteEntries`
- `paletteHooks.tsx` — `useRecordHits`, `useSettingsCommands`

## Neighbours

Uses: [`src/api`](../../api/docs.md), [`src/app`](../../app/docs.md), [`src/app/navigation`](../../app/navigation/docs.md), [`src/auth`](../../auth/docs.md), [`src/commands`](../../commands/docs.md), [`src/hooks`](../../hooks/docs.md), [`src/lib`](../../lib/docs.md), [`src/settings`](../../settings/docs.md), [`src/theme`](../../theme/docs.md).

Used by: [`src/app`](../../app/docs.md), [`src/pages/OnboardingPage/previews`](../../pages/OnboardingPage/previews/docs.md).

Part of [`src/components`](../docs.md).
