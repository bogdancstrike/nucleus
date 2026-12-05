# `src/pages/showcase/guards` — guards

Which dialogs ask before discarding, and which deliberately do not (§74).

## Files

| File | What it is |
| --- | --- |
| `guardedDialogs.ts` | Dialogs that ask before discarding: what they hold costs something to retype. |
| `index.ts` | Which dialogs ask before discarding, and which deliberately do not (§74). |
| `types.ts` | One dialog that holds a form, and what was decided about closing it. |
| `unguardedDialogs.ts` | Dialogs that close without asking, each with the reason nothing is lost. |

## Entry points and exports

- `index.ts` — the folder's import: `LAYERS`, `guardedLayers`, `unguardedLayers`
- `guardedDialogs.ts` — `GUARDED_DIALOGS`
- `unguardedDialogs.ts` — `UNGUARDED_DIALOGS`
