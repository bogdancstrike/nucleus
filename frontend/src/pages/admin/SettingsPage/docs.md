# `src/pages/admin/SettingsPage` — SettingsPage

`/admin/settings` — runtime configuration (§11, §20).

## Files

| File | What it is |
| --- | --- |
| `index.tsx` | `/admin/settings` — runtime configuration (§11, §20) |
| `settingControls.tsx` | The control each kind of setting is edited with — a registry keyed by the kind `controlFor` derives from the setting's declared type |
| `SettingRow.tsx` | One setting, with the control its own declaration asks for |
| `useSettingsPage.ts` | The settings, the category and search in the address, and writing or resetting one |

## Entry points and exports

- `index.tsx` — the folder's import: `controlFor`, `default (SettingsPage)`
- `settingControls.tsx` — `controlFor`, `SettingControl`
- `SettingRow.tsx` — `SettingRow`
- `useSettingsPage.ts` — `useSettingsPage`

## Neighbours

Uses: [`src/api`](../../../api/docs.md), [`src/commands`](../../../commands/docs.md), [`src/components`](../../../components/docs.md), [`src/hooks`](../../../hooks/docs.md), [`src/lib`](../../../lib/docs.md), [`src/settings`](../../../settings/docs.md).

Used by: [`src/app/routes`](../../../app/routes/docs.md).

Part of [`src/pages/admin`](../docs.md).
