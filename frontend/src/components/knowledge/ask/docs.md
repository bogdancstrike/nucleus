# `src/components/knowledge/ask` — Asking a collection

The conversation with one collection: its data hook, turns, thread bar and welcome.

## Files

| File | What it is |
| --- | --- |
| `AnswerTurn.tsx` | One question and its answer (§44) |
| `ScopePicker.tsx` | Which collections a question is answered from: always the one the conversation belongs to, and any others the reader adds |
| `SourceList.tsx` | The passages an answer cites, under it: the number, the file and page, and the quoted words |
| `ThreadBar.tsx` | The conversations of a collection: pick one, forget this one, or start anew |
| `useAsk.ts` | One collection's conversation as data: the thread's turns and the other threads, the suggested questions, and asking and forgetting — with the question in flight and the last failure kept so it can be retried |
| `Welcome.tsx` | What an empty conversation opens on: suggested questions, or why there is nothing to ask yet |

## Entry points and exports

- `AnswerTurn.tsx` — `AnswerTurn`
- `ScopePicker.tsx` — `ScopePicker`
- `SourceList.tsx` — `SourceList`
- `ThreadBar.tsx` — `ThreadBar`
- `useAsk.ts` — `useAsk`
- `Welcome.tsx` — `Welcome`

## Neighbours

Uses: [`src/api`](../../../api/docs.md), [`src/components`](../../docs.md), [`src/components/assistant`](../../assistant/docs.md), [`src/components/genui`](../../genui/docs.md), [`src/components/icons`](../../icons/docs.md), [`src/lib`](../../../lib/docs.md).

Used by: [`src/components/knowledge`](../docs.md).

Part of [`src/components/knowledge`](../docs.md).
