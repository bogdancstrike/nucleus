import { RichAnswer } from "@/components/genui/RichAnswer";

/**
 * An answer as the assistant draws it — the same renderer the chat uses, fed
 * a fixed example, so what the guide shows is what the assistant does. No
 * model is asked: the text is written here, so the example costs no tokens.
 * The places, their photos and the map are drawn exactly as in the chat.
 */
export const EXAMPLE_ANSWER = `Orders are up **12.5%** on last quarter, and the web channel is carrying the growth.

\`\`\`openui-lang
root = Stack([kpis, chart, offices])
kpis = Grid([a, b, c], 3)
a = Kpi("Orders", 1240, "number", 12.5)
b = Kpi("Revenue", 98000, "currency", 8.1)
c = Kpi("Average order", 79, "currency", -3.9)
chart = BarChart("Orders by channel", ["Web", "Phone", "Partner"], [{name: "This quarter", values: [720, 310, 210]}, {name: "Last quarter", values: [590, 330, 182]}])
offices = Places("Where the orders ship from", [{name: "Berlin", lat: 52.52, lon: 13.405, description: "Main warehouse"}, {name: "Lyon", lat: 45.764, lon: 4.8357, description: "Southern hub"}, {name: "Rotterdam", lat: 51.9244, lon: 4.4777, description: "Port and returns"}])
\`\`\`

Ask a follow-up — “why is phone down?” — and the next answer builds on this one.`;

export function AiPreview() {
  return (
    <figure className="nx-ob-preview" data-testid="guide-ai-preview">
      <figcaption>An example answer, drawn by the same renderer as the chat</figcaption>
      <div className="nx-ob-preview-body">
        <RichAnswer text={EXAMPLE_ANSWER} />
      </div>
    </figure>
  );
}
