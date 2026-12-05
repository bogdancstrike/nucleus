/**
 * One ```openui-lang block, drawn live (lazy-loaded: OpenUI and the chart
 * renderers only arrive when an answer actually carries a block).
 */
import { BuiltinActionType, Renderer, type ActionEvent, type OpenUIError } from "@openuidev/react-lang";
import { useMemo, useRef, useState } from "react";

import { loadBlockState, repairRequest, saveBlockState } from "./blockState";

import { describeForm } from "./forms";
import { genuiLibrary } from "./library";
import { toolProvider } from "./tools";
import "@/styles/insights.css";
import "@/styles/genui.css";

/**
 * What a generated button may do outside the block: ask the chat a question
 * (`@ToAssistant`, follow-up chips) or open a link — an app path in this tab,
 * an https page in a new one, nothing else. `@Set`, `@Reset` and `@Run` never
 * get here: the renderer runs them on the block's own state.
 */
export function routeAction(event: ActionEvent, onAsk?: (question: string) => void, open: (url: string) => void = openUrl): void {
  if (event.type === BuiltinActionType.OpenUrl) {
    const url = typeof event.params?.["url"] === "string" ? event.params["url"] : "";
    if (/^\/(?!\/)/.test(url) || /^https:\/\//i.test(url)) open(url);
    return;
  }
  const context = typeof event.params?.["context"] === "string" ? event.params["context"] : "";
  const base = (event.humanFriendlyMessage || context).trim();
  const question = event.formName ? describeForm(base, event.formState) : base;
  if (question) onAsk?.(question);
}

function openUrl(url: string): void {
  if (url.startsWith("/")) window.location.assign(url);
  else window.open(url, "_blank", "noopener,noreferrer");
}

export default function GenUiBlock({ code, streaming, onAsk, stateKey }: {
  code: string; streaming: boolean; onAsk?: (question: string) => void;
  /** Where this block's state is remembered (message id and block index); none means not remembered. */
  stateKey?: string;
}) {
  const [errors, setErrors] = useState<OpenUIError[]>([]);
  const initialState = useMemo(() => loadBlockState(stateKey), [stateKey]);
  const timer = useRef<number>();
  const onStateUpdate = (state: Record<string, unknown>) => {
    window.clearTimeout(timer.current);
    timer.current = window.setTimeout(() => saveBlockState(stateKey, state), 400);
  };
  const failed = !streaming && errors.some((e) => e.severity !== "warning");
  return (
    <div className="nx-genui-block" data-testid="genui-block" aria-busy={streaming || undefined}>
      <Renderer
        response={code}
        library={genuiLibrary}
        isStreaming={streaming}
        onError={setErrors}
        onAction={(event) => routeAction(event, onAsk)}
        initialState={initialState}
        toolProvider={toolProvider}
        onStateUpdate={stateKey ? onStateUpdate : undefined}
      />
      {failed && (
        <details className="nx-genui-errors" data-testid="genui-errors">
          <summary>
            Part of this answer could not be drawn
            {onAsk && (
              <button type="button" className="nx-genui-chip" data-testid="genui-repair" onClick={(e) => { e.preventDefault(); onAsk(repairRequest(errors)); }}>
                Ask to fix it
              </button>
            )}
          </summary>
          <pre>{code}</pre>
        </details>
      )}
    </div>
  );
}
