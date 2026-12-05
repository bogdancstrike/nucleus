import { Segmented } from "antd";
import { useState } from "react";

import type { AssistantMessage } from "@/api/assistant";
import { MessageBubble } from "@/components/assistant/chat/MessageBubble";
import "@/styles/assistant.css";
import "@/styles/onboarding.css";

import { EXAMPLES, type PreviewKey } from "./examples";
import { PreviewStage } from "./previews/PreviewStage";

export { EXAMPLE_ANSWER } from "./examples";

const message = (id: string, role: "user" | "assistant", content: string) => ({
  id, conversation_id: "tour", role, content, mode: "data", status: "complete", citations: [], steps: [], model: null,
  usage: { prompt_tokens: 0, completion_tokens: 0, total_tokens: 0 }, latency_ms: 0, error: null, created_at: "2026-12-01T09:00:00Z",
}) as unknown as AssistantMessage;

/**
 * Answers as the assistant draws them — the chat's own message bubbles and
 * rich answers, fed fixed examples (`examples.ts`), so what the guide shows is
 * what the assistant does. No model is asked. A switch picks the example.
 */
export function AiPreview({ keys }: { keys: PreviewKey[] }) {
  const [chosen, setChosen] = useState<PreviewKey>(keys[0] ?? "charts");
  const example = EXAMPLES[chosen];
  return (
    <figure className="nx-ob-preview" data-testid="guide-ai-preview" data-example={chosen}>
      <figcaption>
        <span>Example answers, drawn by the chat’s own components</span>
        {keys.length > 1 && (
          <Segmented
            aria-label="Example answer"
            value={chosen}
            onChange={(value) => setChosen(value)}
            options={keys.map((key) => ({ value: key, label: EXAMPLES[key].label }))}
            data-testid="guide-preview-pick"
          />
        )}
      </figcaption>
      <PreviewStage key={chosen} width={860} maxHeight={560}>
        <div className="nx-ai-thread" data-testid="guide-preview-question" data-question={example.question}>
          <MessageBubble message={message("q", "user", example.question)} onCopy={() => undefined} />
          <MessageBubble message={message("a", "assistant", example.text)} onCopy={() => undefined} />
        </div>
      </PreviewStage>
    </figure>
  );
}
