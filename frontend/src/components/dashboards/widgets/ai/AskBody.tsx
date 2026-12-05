/**
 * Ask the assistant: a question box answered in place, in Data mode (it reads
 * the records this reader may read), with rich answers. The conversation is a
 * real one, so "Continue in the assistant" picks it up where it stopped.
 */
import { ArrowRightOutlined, SendOutlined } from "@ant-design/icons";
import { Button, Input } from "antd";
import { useRef, useState } from "react";
import { Link } from "react-router-dom";

import { assistantApi, streamTurn } from "@/api/assistant";
import type { DashboardWidget } from "@/api/dashboards";
import { ApiError } from "@/api/client";
import { RichAnswer } from "@/components/genui/RichAnswer";
import "@/styles/genui.css";

export function AskBody({ widget }: { widget: DashboardWidget }) {
  const [question, setQuestion] = useState(widget.config.prompt ?? "");
  const [answer, setAnswer] = useState("");
  const [conversation, setConversation] = useState<string>();
  const [busy, setBusy] = useState(false);
  const [error, setError] = useState("");
  const stop = useRef<AbortController>();

  const ask = async () => {
    const content = question.trim();
    if (!content || busy) return;
    setBusy(true);
    setAnswer("");
    setError("");
    stop.current = new AbortController();
    try {
      const id = conversation ?? (await assistantApi.create({ mode: "data", title: content.slice(0, 80) })).id;
      setConversation(id);
      await streamTurn(id, { content }, (event) => {
        if (event.type === "delta") setAnswer((text) => text + event.text);
        if (event.type === "done") setAnswer(event.message.content);
        if (event.type === "error") setError(event.message);
      }, stop.current.signal);
    } catch (caught) {
      setError(caught instanceof ApiError ? caught.message : "The assistant could not answer just now.");
    } finally {
      setBusy(false);
    }
  };

  return (
    <div className="nx-genui-wask" data-testid="ai-ask">
      <div className="nx-genui-wask-row">
        <Input
          aria-label="Ask the assistant"
          placeholder="Ask about your records…"
          value={question}
          onChange={(event) => setQuestion(event.target.value)}
          onPressEnter={() => void ask()}
        />
        <Button type="primary" aria-label="Ask" icon={<SendOutlined />} loading={busy} onClick={() => void ask()} />
      </div>
      <div className="nx-genui-wask-answer" aria-live="polite">
        {error ? <p className="nx-genui-wask-error">{error}</p> : answer ? <RichAnswer text={answer} streaming={busy} /> : null}
      </div>
      {conversation && !busy && (
        <Link className="nx-genui-wask-more" to={`/assistant/${conversation}`}>
          Continue in the assistant <ArrowRightOutlined />
        </Link>
      )}
    </div>
  );
}
