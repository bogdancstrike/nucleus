# `src/pages/AssistantPage` — AssistantPage

`/assistant` — the chatbot, with the history of past conversations (§41).

## Files

| File | What it is |
| --- | --- |
| `index.tsx` | `/assistant` — the chatbot, with the history of past conversations (§41) |
| `ConversationRail.tsx` | The rail of past conversations: a new chat, the project switcher, a search, and each conversation with rename, move to a project and delete |
| `ProjectDrawer.tsx` | A project's name and instructions, opened from the address (`?panel=project`) so Back closes it; asks before discarding |
| `ProjectSwitcher.tsx` | The rail's project switcher: narrow to a project, to none, or all (`?project=`), and make, rename, re-instruct or delete one |
| `SavedPrompts.tsx` | The reader's saved prompts in the settings drawer, to change or delete |
| `ToolSwitches.tsx` | The Data-mode tools, each with a switch — the `assistant.tools_off` preference |
| `useAssistantAddress.ts` | What the page shows, in its address: the conversation (path), the project (`?project=<id>|none`) and the side panel (`?panel=`) |
| `useConversationActions.ts` | Renaming and deleting a conversation from the rail |
| `useProjects.ts` | The reader's assistant projects as data: list, create, rename, re-instruct, delete, and filing a conversation in one |
| `SettingsDrawer.tsx` | The assistant's settings (§41): how it answers, the reader's own instructions, rich answers, and how much history it keeps before summarising |

## Tests

`AssistantLibrary.test.tsx`, `AssistantPage.test.tsx`, `AssistantProjects.test.tsx`, `AssistantSettings.test.tsx`.

## Entry points and exports

- `index.tsx` — the folder's import: `default (AssistantPage)`
- `ConversationRail.tsx` — `ConversationRail`
- `ProjectDrawer.tsx` — `ProjectDrawer`
- `ProjectSwitcher.tsx` — `ProjectSwitcher`
- `SavedPrompts.tsx` — `SavedPrompts`
- `SettingsDrawer.tsx` — `SettingsDrawer`
- `ToolSwitches.tsx` — `ToolSwitches`
- `useAssistantAddress.ts` — `useAssistantAddress`
- `useConversationActions.ts` — `useConversationActions`
- `useProjects.ts` — `useProjects`

## Neighbours

Uses: [`src/api`](../../api/docs.md), [`src/app`](../../app/docs.md), [`src/commands`](../../commands/docs.md), [`src/components`](../../components/docs.md), [`src/components/assistant`](../../components/assistant/docs.md), [`src/components/icons`](../../components/icons/docs.md), [`src/hooks`](../../hooks/docs.md), [`src/lib`](../../lib/docs.md), [`src/settings`](../../settings/docs.md).

Used by: [`src/app/routes`](../../app/routes/docs.md).

Part of [`src/pages`](../docs.md).
