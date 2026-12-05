import { Button, Input, Segmented } from "antd";
import { SendOutlined } from "@ant-design/icons";

import type { AssistantMessage } from "@/api/assistant";
import { MessageBubble } from "@/components/assistant/chat/MessageBubble";
import { PageHeader } from "@/components/PageHeader";
import { useUrlParam } from "@/framework";
import "@/styles/assistant.css";
import "@/styles/genui.css";

// An answer is prose plus an openui-lang block; <RichAnswer> (inside the bubble) draws the block live.
const answer = (intro: string, code: string) => `${intro}\n\n\`\`\`openui-lang\n${code.trim()}\n\`\`\``;
const ANSWERS = {
  kpis: answer("Orders are up **12.5%** on last quarter; the web carries the growth.", `
root = Stack([kpis, bars])
kpis = Grid([Kpi("Orders", 1240, "number", 12.5), Kpi("Revenue", 98000, "currency", 8.1), Kpi("Average order", 79, "currency", -3.9)], 3)
bars = BarChart("Orders by channel", ["Web", "Phone", "Partner"], [{name: "This quarter", values: [720, 310, 210]}, {name: "Last quarter", values: [590, 330, 182]}])
`),
  places: answer("Three offices, each with a photo, then all of them on one map.", `
root = Stack([p])
p = Places("European offices", [{name: "Berlin", lat: 52.52, lon: 13.405, description: "Headquarters · 140 people", wiki: "Berlin"}, {name: "Lyon", lat: 45.764, lon: 4.8357, description: "Southern hub · 38 people", wiki: "Lyon"}, {name: "Rotterdam", lat: 51.9244, lon: 4.4777, description: "Logistics · 52 people", wiki: "Rotterdam"}])
`),
  calculator: answer("Drag the inputs — the answer is worked out in your browser as you go.", `
root = Stack([inputs, results])
$tickets = 4200
$minutes = 12
inputs = Card("Your assumptions", [Slider("Tickets per month", $tickets, 500, 20000, 100), Slider("Minutes per ticket", $minutes, 2, 60, 1, "min")])
load = $tickets * $minutes / 60
results = Grid([Metric("Workload", load, "h", 0), Metric("Agents needed", @Ceil(load / 102), "", 0, "success", "at 85% of 120 h")], 2)
`),
};
type Topic = keyof typeof ANSWERS;
const QUESTIONS: Record<Topic, string> = {
  kpis: "How did orders do this quarter, by channel?",
  places: "Where are our offices?",
  calculator: "How many agents do we need for next month’s tickets?",
};

const message = (id: string, role: "user" | "assistant", content: string) =>
  ({ id, conversation_id: "c", role, content, mode: "data", status: "complete", citations: [], steps: [], model: null, usage: { prompt_tokens: 0, completion_tokens: 0, total_tokens: 0 }, latency_ms: 0, error: null, created_at: "2026-12-01T09:00:00Z" }) as unknown as AssistantMessage;

export default function AiChatTemplate() {
  // The open example lives in the address, so Back returns to the previous one.
  const [topic, setTopic] = useUrlParam("answer", { fallback: "kpis", allowed: ["kpis", "places", "calculator"] });
  const shown = topic;
  return (
    <div className="nx-ad">
      <PageHeader
        title={<>Ask your <em>data</em></>}
        subtitle="Answers are live components — drag a slider, hover a bar"
        actions={<Segmented aria-label="Example" value={shown} onChange={(value) => setTopic(value as Topic)} options={[{ value: "kpis", label: "KPIs" }, { value: "places", label: "Places" }, { value: "calculator", label: "Calculator" }]} />}
      />
      <div className="nx-ai-thread">
        <MessageBubble message={message("q", "user", QUESTIONS[shown])} onCopy={() => undefined} />
        <MessageBubble message={message("a", "assistant", ANSWERS[shown])} onCopy={() => undefined} />
      </div>
      <div className="nx-ad-bar">
        <Input.TextArea className="nx-ad-grow" autoSize={{ minRows: 1, maxRows: 4 }} placeholder="Ask about orders, customers, tickets…" aria-label="Your question" />
        <Button type="primary" icon={<SendOutlined />} aria-label="Send" />
      </div>
    </div>
  );
}
