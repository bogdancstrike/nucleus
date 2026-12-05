/**
 * One ```openui-lang block, drawn live (lazy-loaded: OpenUI and the chart
 * renderers only arrive when an answer actually carries a block).
 */
import { Renderer, type OpenUIError } from "@openuidev/react-lang";
import { useState } from "react";

import { genuiLibrary } from "./library";
import "@/styles/insights.css";
import "@/styles/genui.css";

export default function GenUiBlock({ code, streaming, onAsk }: { code: string; streaming: boolean; onAsk?: (question: string) => void }) {
  const [errors, setErrors] = useState<OpenUIError[]>([]);
  return (
    <div className="nx-genui-block" data-testid="genui-block" aria-busy={streaming || undefined}>
      <Renderer
        response={code}
        library={genuiLibrary}
        isStreaming={streaming}
        onError={setErrors}
        onAction={(event) => {
          if (event.humanFriendlyMessage) onAsk?.(event.humanFriendlyMessage);
        }}
      />
      {!streaming && errors.some((e) => e.severity !== "warning") && (
        <details className="nx-genui-errors" data-testid="genui-errors">
          <summary>Part of this answer could not be drawn</summary>
          <pre>{code}</pre>
        </details>
      )}
    </div>
  );
}
