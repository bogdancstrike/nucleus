# `src/commands` — Page commands for the palette

`CommandContext`: the command palette's registry. Pages contribute their own commands with `usePageCommands`, so Ctrl K offers what the current page can do.

## Files

| File | What it is |
| --- | --- |
| `CommandContext.tsx` | Page-contributed commands (§31) |

## Tests

`CommandContext.test.tsx`.

## Entry points and exports

- `CommandContext.tsx` — `isTyping`, `aLayerOwnsTheKeyboard`, `CommandProvider`, `useCommands`, `usePageCommands`

## Neighbours

Uses: [`src/settings`](../settings/docs.md).

Used by: [`src`](../docs.md), [`src/app/shell`](../app/shell/docs.md), [`src/components/CommandPalette`](../components/CommandPalette/docs.md), [`src/components/assistant`](../components/assistant/docs.md), [`src/components/decisions`](../components/decisions/docs.md), [`src/pages`](../pages/docs.md), [`src/pages/ActivityPage`](../pages/ActivityPage/docs.md), [`src/pages/AnalyticsPage`](../pages/AnalyticsPage/docs.md), [`src/pages/AnnouncementsPage`](../pages/AnnouncementsPage/docs.md), [`src/pages/AssistantPage`](../pages/AssistantPage/docs.md), [`src/pages/AuditExplorerPage`](../pages/AuditExplorerPage/docs.md), [`src/pages/CalendarPage`](../pages/CalendarPage/docs.md), [`src/pages/ChartBuilderPage`](../pages/ChartBuilderPage/docs.md), [`src/pages/ChatPage`](../pages/ChatPage/docs.md), and 67 more.

Part of [`src`](../docs.md).
