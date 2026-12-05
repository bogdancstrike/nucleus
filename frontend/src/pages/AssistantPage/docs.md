# `src/pages/AssistantPage` — The assistant page

`/assistant` and `/assistant/<id>` (§41): the conversation rail (search, rename, delete, usage) beside one conversation (`components/assistant/AssistantChat`), and the assistant's settings in a drawer opened from the address (`?panel=settings`, so Back closes it).

## Files

| File | What it is |
| --- | --- |
| `index.tsx` | The page: rail, chat, settings drawer and rename modal; the open conversation is the path, the open panel a search parameter |
| `SettingsDrawer.tsx` | The assistant's settings — answer style, own instructions, rich answers, autocompact, context budget — saved as each changes to the `assistant` preference section |

## Tests

`AssistantPage.test.tsx`, `AssistantSettings.test.tsx`.

## Entry points and exports

- `index.tsx` — default `AssistantPage`
- `SettingsDrawer.tsx` — `SettingsDrawer`

## Neighbours

Uses: [`src/api`](../../api/docs.md), [`src/components/assistant`](../../components/assistant/docs.md), [`src/settings`](../../settings/docs.md), [`src/app`](../../app/docs.md).

Used by: [`src/app/routes`](../../app/routes/docs.md).

Part of [`src/pages`](../docs.md).
