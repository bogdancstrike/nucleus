# `src/pages/AssistantPage` — AssistantPage

`/assistant` — the chatbot, with the history of past conversations (§41).

## Files

| File | What it is |
| --- | --- |
| `index.tsx` | `/assistant` — the chatbot, with the history of past conversations (§41) |
| `SettingsDrawer.tsx` | The assistant's settings (§41): how it answers, the reader's own instructions, rich answers, and how much history it keeps before summarising |

## Tests

`AssistantPage.test.tsx`, `AssistantSettings.test.tsx`.

## Entry points and exports

- `index.tsx` — the folder's import: `default (AssistantPage)`
- `SettingsDrawer.tsx` — `SettingsDrawer`

## Neighbours

Uses: [`src/api`](../../api/docs.md), [`src/app`](../../app/docs.md), [`src/commands`](../../commands/docs.md), [`src/components`](../../components/docs.md), [`src/components/assistant`](../../components/assistant/docs.md), [`src/components/icons`](../../components/icons/docs.md), [`src/hooks`](../../hooks/docs.md), [`src/lib`](../../lib/docs.md), [`src/settings`](../../settings/docs.md).

Used by: [`src/app/routes`](../../app/routes/docs.md).

Part of [`src/pages`](../docs.md).
