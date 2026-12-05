# `src/components/assistant/chat` — One assistant conversation

The parts of a conversation: its data hook (`useAssistantChat`), the empty thread, the answer streaming in, and `MessageBubble`, which draws a message and its rich OpenUI answer.

## Files

| File | What it is |
| --- | --- |
| `ContextMeter.tsx` | How full this conversation's context is — what is sent to the model each turn, against the reader's budget — and a way to compact it now |
| `EmptyThread.tsx` | A conversation with nothing in it yet: what to ask, by mode |
| `LiveAnswer.tsx` | The answer being written: the question, the tools it is using, the text so far |
| `MessageBubble.tsx` | Exports `MessageBubble`. |
| `PromptLibrary.tsx` | The saved prompts, from the composer: a button that opens them with a search; choosing one puts its text in the box and stamps it as used; "Save as prompt" keeps what was typed |
| `PromptModal.tsx` | Saving a prompt, or changing one: a title and the text; asks before discarding |
| `useAssistantChat.ts` | One conversation as data: its messages, its mode and sources (held locally until the first message creates it), the answer streaming in, and the actions — send a turn, regenerate, stop, change mode or sources |

## Tests

`MessageBubble.test.tsx`.

## Entry points and exports

- `ContextMeter.tsx` — `ContextMeter`
- `EmptyThread.tsx` — `EmptyThread`
- `LiveAnswer.tsx` — `LiveAnswer`
- `MessageBubble.tsx` — `MessageBubble`
- `PromptLibrary.tsx` — `PromptLibrary`
- `PromptModal.tsx` — `PromptModal`, `titleFrom`
- `useAssistantChat.ts` — `useAssistantChat`

## Neighbours

Uses: [`src/api`](../../../api/docs.md), [`src/components/assistant`](../docs.md), [`src/components/genui`](../../genui/docs.md), [`src/components/icons`](../../icons/docs.md), [`src/lib`](../../../lib/docs.md).

Used by: [`src/components/assistant`](../docs.md), [`src/pages/OnboardingPage`](../../../pages/OnboardingPage/docs.md), [`src/pages/showcase/docs/templates`](../../../pages/showcase/docs/templates/docs.md).

Part of [`src/components/assistant`](../docs.md).
