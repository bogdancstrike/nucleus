/**
 * An assistant answer: Markdown, with any OpenUI blocks drawn in place.
 *
 * Used by every surface that shows a model's answer — the assistant chat, the
 * live (streaming) answer and Ask your documents — so a chart looks the same
 * everywhere. A block that fails to load or throws falls back to its code.
 */
import { Component, createContext, lazy, Suspense, useContext, type ReactNode } from "react";
import { Skeleton } from "antd";

import { Markdown } from "@/components/assistant/Markdown";

import { segments } from "./segments";
import "@/styles/genui.css";

const GenUiBlock = lazy(() => import("./GenUiBlock"));

/** What a clicked follow-up does: asks it in the conversation the answer belongs to. */
export const AskContext = createContext<((question: string) => void) | undefined>(undefined);

class Fallback extends Component<{ code: string; children: ReactNode }, { failed: boolean }> {
  state = { failed: false };
  static getDerivedStateFromError() {
    return { failed: true };
  }
  render() {
    return this.state.failed ? <pre className="nx-genui-raw">{this.props.code}</pre> : this.props.children;
  }
}

export function RichAnswer({ text, streaming = false, onNavigate, stateKey }: {
  text: string; streaming?: boolean; onNavigate?: () => void;
  /** The message id: each block's state is remembered under it (`blockState.ts`). */
  stateKey?: string;
}) {
  const onAsk = useContext(AskContext);
  return (
    <>
      {segments(text).map((part, index) =>
        part.kind === "text" ? (
          <Markdown key={index} text={part.text} onNavigate={onNavigate} />
        ) : (
          <Fallback key={index} code={part.code}>
            <Suspense fallback={<Skeleton active paragraph={{ rows: 3 }} />}>
              <GenUiBlock code={part.code} streaming={streaming && part.open} onAsk={onAsk}
                stateKey={stateKey && !streaming ? `${stateKey}:${index}` : undefined} />
            </Suspense>
          </Fallback>
        ),
      )}
    </>
  );
}
