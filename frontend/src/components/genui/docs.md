# `src/components/genui` — Generative UI (OpenUI)

Live components inside assistant answers and AI widgets, on [OpenUI](https://www.openui.com/docs) (`@openuidev/react-lang`). A model writes an ```` ```openui-lang ```` block; `GenUiBlock` renders it against the component library here. The library wraps the insight renderers (charts, KPIs, tables, maps), adds inputs bound to `$variables`, forms, dashboards and prose, and — in Data mode — `Query()` over read-only platform tools that run in the browser as the signed-in reader.

The model's prompt is generated from this library (`prompt.ts`) and committed for the backend as `backend/src/services/ai/assistant/openui_prompt.txt` (General) and `openui_data_prompt.txt` (Data); `prompt.test.ts` fails when they drift (`UPDATE_OPENUI_PROMPT=1` rewrites them).

## Files

| File | What it is |
| --- | --- |
| `library.tsx` | `createLibrary`: every component, grouped for the prompt, plus the `@` functions |
| `GenUiBlock.tsx` | One block drawn live: actions routed (ask / open link), per-answer state kept, render errors offered back for repair, `toolProvider` for `Query()` |
| `RichAnswer.tsx` | An answer split into Markdown and blocks; blocks lazy-loaded behind an error boundary |
| `segments.ts` | Splitting an answer into text and (possibly still-streaming) openui-lang segments |
| `blockState.ts` | A block's state per message in localStorage (debounced, capped) and the repair request text |
| `tools.ts` | The tools `Query()` may call — `run_analysis`, `list_records`, `map_places` — over the platform API, results shaped for the components; their specs for the prompt; the period vocabulary |
| `prompt.ts` | The model's prompt per mode, generated from the library (preamble, rules, examples, tool examples) |
| `node.tsx` | `Node` (an insight block from raw props) and the shared `tone` enum |
| `interactive.tsx` | Live Metric / Text / Meter and the containers: Card, Tabs, Accordion, Button(s) |
| `inputs.tsx` | Slider, NumberField, Choice, MultiChoice, Switch, Checkbox, TextField, TextArea, DateField — each a reactive `$variable` |
| `fields.tsx` | The field frame and validation rules shared by the inputs |
| `forms.tsx` | Form (validated, sent once back to the chat) and Dashboard; `describeForm` |
| `prose.tsx` | Callout, Steps, Quote, FollowUps |
| `functions.ts` | `@Format`, `@Clamp`, `@Pow`, `@Percent` |

## Folders

- [`src/components/genui/media`](media/docs.md) — Places, Map and Gallery (Wikipedia photos)

## Tests

`blockState.test.tsx`, `Interactive.test.tsx`, `prompt.test.ts`, `RichAnswer.test.tsx`, `tools.test.tsx`.

## Entry points and exports

- `GenUiBlock.tsx` — default `GenUiBlock`, `routeAction`
- `RichAnswer.tsx` — `RichAnswer`, `AskContext`
- `library.tsx` — `genuiLibrary`, `GENUI_COMPONENTS`
- `prompt.ts` — `assistantUiPrompt`
- `tools.ts` — `toolProvider`, `TOOL_SPECS`, `PERIODS`, `period`, `shapeAnalysis`
- `blockState.ts` — `loadBlockState`, `saveBlockState`, `repairRequest`
- `segments.ts` — `segments`, `plainText`
- `forms.tsx` — `forms`, `describeForm`
- `fields.tsx` — `Field`, `rules`, `fieldName`, `useFieldRules`
- `functions.ts` — `genuiFunctions`, `bytes`

## Neighbours

Uses: [`src/api`](../../api/docs.md), [`src/components/insights`](../insights/docs.md), [`src/components/assistant`](../assistant/docs.md), [`src/styles`](../../styles/docs.md).

Used by: [`src/components/assistant`](../assistant/docs.md), [`src/components/assistant/chat`](../assistant/chat/docs.md), [`src/components/dashboards/widgets/ai`](../dashboards/widgets/ai/docs.md), [`src/components/dashboards/widgets/modal`](../dashboards/widgets/modal/docs.md), [`src/test`](../../test/docs.md).

Part of [`src/components`](../docs.md).
