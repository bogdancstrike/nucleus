import { QueryClient } from "@tanstack/react-query";
import { fireEvent, screen, waitFor } from "@testing-library/react";
import userEvent from "@testing-library/user-event";
import { Form } from "antd";
import { http, HttpResponse } from "msw";
import { describe, expect, it, vi } from "vitest";

import type { AnalysisCatalogue } from "@/api/analysis";
import type { DashboardWidget } from "@/api/dashboards";
import { queryKeys } from "@/lib/queryKeys";
import { analysisCatalogue, explorerCatalogue } from "@/test/handlers";
import { renderWithProviders } from "@/test/render";
import { server } from "@/test/server";

import { WidgetBody } from "../../WidgetBody";
import { configFor, initialValues } from "../modal/configFor";
import { AI_FIELDS } from "../modal/AiFields";
import { widgetFacts } from "./facts";

vi.mock("echarts-for-react", () => ({ default: () => <div data-testid="echarts" /> }));

const widget = (id: string, kind: string, config: Record<string, unknown> = {}, title = kind): DashboardWidget => ({
  id, kind: kind as DashboardWidget["kind"], title, subtitle: null, x: 0, y: 0, width: 6, height: 3, position: 0, config,
});
const analysis = { measures: [{ key: "count" }], totals: { count: 8 }, description: "Orders by channel",
  rows: [{ keys: ["web"], values: { count: 5 } }, { keys: ["phone"], values: { count: 3 } }] };

function draw(target: DashboardWidget, siblings: DashboardWidget[] = []) {
  const props = { period: "last_30_days", catalogue: analysisCatalogue as unknown as AnalysisCatalogue, resources: explorerCatalogue.items };
  // The siblings are drawn too: the briefing reads what they fetched.
  return renderWithProviders(
    <>
      {siblings.map((s) => <WidgetBody key={s.id} widget={s} {...props} />)}
      <WidgetBody widget={target} {...props} siblings={siblings} dashboardTitle="Sales" />
    </>,
  );
}

describe("the facts an AI briefing reads", () => {
  it("are the numbers the other widgets drew, from the cache, never the AI widgets", () => {
    const client = new QueryClient();
    client.setQueryData(queryKeys.analysis("widget", "w1", { any: 1 }), analysis);
    client.setQueryData(queryKeys.entityInsights("task", undefined, undefined), {
      total: 40, metrics: [{ key: "open", label: "Open", value: 12, format: "number" }, { key: "late", label: "Late", value: 6.5, format: "percent" }] });
    const facts = widgetFacts(client, [widget("w1", "BAR_CHART", {}, "Channels"), widget("w2", "KPI", { entity: "task" }, "Tasks"),
      widget("w3", "LIST", { entity: "nothing" }), widget("w4", "AI_BRIEF")]);
    expect(facts).toEqual([
      { title: "Channels", kind: "BAR_CHART", description: "Orders by channel", total: 8,
        rows: [{ label: "web", values: { count: 5 } }, { label: "phone", values: { count: 3 } }] },
      { title: "Tasks", kind: "KPI", total: 40, rows: [{ label: "Open", values: { open: 12 } }, { label: "Late (percent)", values: { late: 6.5 } }] },
    ]);
  });
});

describe("the AI widgets on a dashboard", () => {
  it("a briefing waits for the other widgets, sends their numbers and can be written again", async () => {
    const bodies: Record<string, unknown>[] = [];
    server.use(http.post("/platform/api/assistant/widgets/brief", async ({ request }) => {
      const body = (await request.json()) as Record<string, unknown>;
      bodies.push(body);
      return HttpResponse.json({ text: body["refresh"] ? "**Again.**" : "**Web leads.**\n- web 5", source: "ai", model: "m",
        widgets: 1, generated_at: "", cached: false });
    }));
    draw(widget("b", "AI_BRIEF", { focus: "channels" }), [widget("c", "BAR_CHART", { entity: "order", dimension: "channel" }, "Channels")]);
    expect(await screen.findByText("Web leads.", {}, { timeout: 10_000 })).toBeInTheDocument();
    expect(bodies[0]).toMatchObject({ title: "Sales", focus: "channels", facts: [{ title: "Channels", kind: "BAR_CHART" }] });
    expect(screen.getByText(/Written by the assistant from 1 widget$/)).toBeInTheDocument();
    await userEvent.click(screen.getByRole("button", { name: "Write the briefing again" }));
    expect(await screen.findByText("Again.")).toBeInTheDocument();
  });

  it("a briefing on a dashboard with nothing to read says so", async () => {
    draw(widget("b", "AI_BRIEF"), [widget("t", "AI_ASK")]);
    expect(await screen.findByText(/Nothing to read yet/)).toBeInTheDocument();
  });

  it("an AI chart draws its stored program live, and asks for one until it has it", async () => {
    server.use(http.post("/platform/api/analysis/run", () => HttpResponse.json({ ...analysis, resource_type: "order",
      dimensions: [{ field: "channel", label: "Channel", kind: "enum", granularity: "" }],
      measures: [{ key: "count", label: "Orders", aggregation: "count", field: "", format: "number" }] })));
    const { unmount } = draw(widget("a", "AI_CHART", { prompt: "orders" }));
    expect(await screen.findByText(/Nothing chosen yet/)).toBeInTheDocument();
    unmount();
    draw(widget("a", "AI_CHART", { program: `root = Stack([k])
q = Query("run_analysis", {dataset: "order", dimensions: ["channel"]}, {total: 0})
k = Kpi("Orders", q.total)` }));
    await waitFor(() => expect(screen.getByTestId("insight-kpi-value")).toHaveTextContent("8"), { timeout: 10_000 });
  });

  it("ask the assistant answers in place in Data mode and links to the conversation", async () => {
    const created: unknown[] = [];
    server.use(
      http.post("/platform/api/assistant/conversations", async ({ request }) => {
        created.push(await request.json());
        return HttpResponse.json({ id: "c-9", title: "x", mode: "data", messages: [] }, { status: 201 });
      }),
      http.post("/platform/api/assistant/conversations/c-9/messages", () => new HttpResponse(
        'event: delta\ndata: {"text": "Acme "}\n\nevent: done\ndata: {"message": {"id": "m", "role": "assistant", "content": "Acme ordered the most."}}\n\n',
        { headers: { "Content-Type": "text/event-stream" } })),
    );
    draw(widget("q", "AI_ASK", { prompt: "Who ordered most?" }));
    expect(screen.getByLabelText("Ask the assistant")).toHaveValue("Who ordered most?");
    await userEvent.click(screen.getByRole("button", { name: "Ask" }));
    expect(await screen.findByText("Acme ordered the most.")).toBeInTheDocument();
    expect(created[0]).toMatchObject({ mode: "data" });
    expect(screen.getByRole("link", { name: /Continue in the assistant/ })).toHaveAttribute("href", "/assistant/c-9");
  });

  it("ask the assistant shows a refusal in place", async () => {
    server.use(http.post("/platform/api/assistant/conversations", () => HttpResponse.json({ error: "forbidden", message: "No assistant for you" }, { status: 403 })));
    draw(widget("q", "AI_ASK"));
    fireEvent.change(screen.getByLabelText("Ask the assistant"), { target: { value: "hi" } });
    fireEvent.keyDown(screen.getByLabelText("Ask the assistant"), { key: "Enter", code: "Enter", charCode: 13 });
    expect(await screen.findByText("No assistant for you")).toBeInTheDocument();
  });
});

describe("configuring an AI widget", () => {
  it("keeps only what each AI kind reads", () => {
    const values = { ...initialValues(null, "AI_CHART", []), focus: " late orders ", prompt: " revenue ", program: "root = Stack([])" };
    expect(configFor("AI_CHART", values)).toEqual({ prompt: "revenue", program: "root = Stack([])" });
    expect(configFor("AI_BRIEF", values)).toEqual({ focus: "late orders" });
    expect(configFor("AI_ASK", { ...values, prompt: "" })).toEqual({});
  });

  it("composes an AI chart with the assistant and previews it", async () => {
    const Chart = AI_FIELDS.AI_CHART!;
    server.use(http.post("/platform/api/assistant/widgets/program", () =>
      HttpResponse.json({ prompt: "x", program: 'root = Stack([t])\nt = Text("Composed")', model: "m" })));
    renderWithProviders(<Form><Chart /></Form>);
    await userEvent.click(screen.getByRole("button", { name: /Compose with the assistant/ }));
    expect(await screen.findByText("Say what the chart should show")).toBeInTheDocument();
    await userEvent.type(screen.getByLabelText("Describe it"), "revenue by month");
    await userEvent.click(screen.getByRole("button", { name: /Compose with the assistant/ }));
    expect(await screen.findByText("Composed", {}, { timeout: 10_000 })).toBeInTheDocument();
    expect(screen.getByRole("button", { name: /Compose again/ })).toBeInTheDocument();
  });

  it("says when the assistant could not compose, and offers the other fields", async () => {
    const Chart = AI_FIELDS.AI_CHART!;
    const Brief = AI_FIELDS.AI_BRIEF!;
    const Ask = AI_FIELDS.AI_ASK!;
    server.use(http.post("/platform/api/assistant/widgets/program", () => HttpResponse.json({ error: "validation", message: "Try describing it differently." }, { status: 400 })));
    renderWithProviders(<Form initialValues={{ prompt: "zzz" }}><Chart /><Brief /><Ask /></Form>);
    expect(screen.getByLabelText("What matters most")).toBeInTheDocument();
    await userEvent.click(screen.getByRole("button", { name: /Compose with the assistant/ }));
    expect(await screen.findByText("Try describing it differently.")).toBeInTheDocument();
  });
});
