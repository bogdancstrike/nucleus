# `src/pages/entities/DevicesFleetPage` — DevicesFleetPage

Devices as a fleet monitor (§7, §65).

## Files

| File | What it is |
| --- | --- |
| `DeviceCard.tsx` | How stale a reading is, as the three words an operator would use. |
| `FleetSummary.tsx` | The fleet before any unit: what is down, what is about to be, what is out on purpose — then the fleet by state, kind and site. |
| `index.tsx` | Devices as a fleet monitor (§7, §65). |
| `types.ts` | The fields the fleet asks for, and the row they come back as. |

## Entry points and exports

- `index.tsx` — the folder's import: `default (DevicesFleetPage)`
- `DeviceCard.tsx` — `DeviceCard`
- `FleetSummary.tsx` — `FleetSummary`
- `types.ts` — `COLUMNS`

## Neighbours

Uses: [`src/commands`](../../../commands/docs.md), [`src/components`](../../../components/docs.md), [`src/components/records`](../../../components/records/docs.md), [`src/entities`](../../../entities/docs.md), [`src/entities/EntityChrome`](../../../entities/EntityChrome/docs.md), [`src/entities/list`](../../../entities/list/docs.md), [`src/lib`](../../../lib/docs.md), [`src/theme`](../../../theme/docs.md).

Used by: [`src/app/routes`](../../../app/routes/docs.md).

Part of [`src/pages/entities`](../docs.md).
