# `src/components/assistant` — The AI assistant

The assistant's chat (General and Data modes, streamed answers), its launcher on every page (⌘J), the daily brief on Home, natural-language Explorer filters, page help and the Markdown it writes (§41–46). `chat/` holds the conversation's parts.

## Files

| File | What it is |
| --- | --- |
| `AssistantChat.tsx` | One conversation with the assistant: the messages, a General / Data toggle, and a composer that streams the answer in as it is written (§41) |
| `AssistantLauncher.tsx` | The assistant, one press away on every page (§41): a floating button and ⌘J / Ctrl-J open a side panel holding the same chat as `/assistant` |
| `citeContext.ts` | How an answer draws its numbered citations |
| `DailyBrief.tsx` | The daily brief on Home (§45): the AI version of "what is waiting on you" |
| `DescribeFilters.tsx` | Natural-language filters for the Data Explorer (§23, §42) |
| `Markdown.tsx` | The Markdown the assistant writes, as React elements |
| `PageAsk.tsx` | "Ask about this page" — the adaptive half of the page tour (§46) |
| `SourcePicker.tsx` | "Records · 2 collections" — what the button says the turn will read |

## Folders

- [`src/components/assistant/chat`](chat/docs.md) — One assistant conversation

## Tests

`AssistantChat.test.tsx`, `AssistantLauncher.test.tsx`, `DailyBrief.test.tsx`, `DescribeFilters.test.tsx`, `Markdown.test.tsx`, `PageAsk.test.tsx`, `SourcePicker.test.tsx`.

## Entry points and exports

- `AssistantChat.tsx` — `AssistantChat`
- `AssistantLauncher.tsx` — `AssistantLauncher`
- `citeContext.ts` — `CiteContext`
- `DailyBrief.tsx` — `DailyBrief`
- `DescribeFilters.tsx` — `stashPending`, `takePending`, `AskData`, `DescribeFilters`
- `Markdown.tsx` — `inline`, `Markdown`
- `PageAsk.tsx` — `visibleControls`, `highlight`, `PageAsk`
- `SourcePicker.tsx` — `DEFAULT_SOURCES`, `describeSources`, `SourcePicker`

## Neighbours

Uses: [`src/api`](../../api/docs.md), [`src/app`](../../app/docs.md), [`src/auth`](../../auth/docs.md), [`src/commands`](../../commands/docs.md), [`src/components`](../docs.md), [`src/components/genui`](../genui/docs.md), [`src/components/icons`](../icons/docs.md), [`src/lib`](../../lib/docs.md), [`src/settings`](../../settings/docs.md), [`src/styles`](../../styles/docs.md).

Used by: [`src`](../../docs.md), [`src/app`](../../app/docs.md), [`src/components/dashboards/widgets/ai`](../dashboards/widgets/ai/docs.md), [`src/components/explorer/AdvancedSearchDrawer`](../explorer/AdvancedSearchDrawer/docs.md), [`src/components/genui`](../genui/docs.md), [`src/components/knowledge/ask`](../knowledge/ask/docs.md), [`src/pages/AssistantPage`](../../pages/AssistantPage/docs.md), [`src/pages/DataExplorerPage`](../../pages/DataExplorerPage/docs.md), [`src/pages/HomePage`](../../pages/HomePage/docs.md).

Part of [`src/components`](../docs.md).
