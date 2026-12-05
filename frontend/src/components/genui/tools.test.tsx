import { render, screen, waitFor, within } from "@testing-library/react";
import userEvent from "@testing-library/user-event";
import { http, HttpResponse } from "msw";
import { describe, expect, it, vi } from "vitest";

import type { AnalysisResult } from "@/api/analysis";
import { server } from "@/test/server";
import { AppearanceProvider } from "@/theme/AppearanceProvider";

import GenUiBlock from "./GenUiBlock";
import { period, shapeAnalysis, toolProvider } from "./tools";

vi.mock("echarts-for-react", () => ({ default: ({ option }: { option: { xAxis?: { data?: string[] } } }) => <div data-testid="echarts">{option.xAxis?.data?.join("|")}</div> }));
vi.mock("leaflet", () => ({ default: {} }));

const analysis = (over: Partial<AnalysisResult>): AnalysisResult => ({
  resource_type: "order", resource_label: "Orders", path: "/orders", dimensions: [{ field: "channel", label: "Channel", kind: "enum", granularity: "" }],
  measures: [{ key: "count", label: "Orders", aggregation: "count", field: "", format: "number" }],
  rows: [{ keys: ["web"], values: { count: 5 } }, { keys: ["phone"], values: { count: 3 } }], totals: { count: 8 }, matched: 8,
  truncated: false, other: null, period: { key: "all_time", field: "placed_at", from: null, to: null }, description: "Orders by channel", generated_at: "",
  ...over,
});

describe("shaping an analysis for charts", () => {
  it("one dimension: a series per measure; two dimensions: a series per second value", () => {
    expect(shapeAnalysis(analysis({}))).toMatchObject({ categories: ["web", "phone"], series: [{ name: "Orders", values: [5, 3] }],
      items: [{ title: "web", value: 5 }, { title: "phone", value: 3 }], total: 8, matched: 8 });
    const two = shapeAnalysis(analysis({
      dimensions: [{ field: "channel", label: "C", kind: "enum", granularity: "" }, { field: "status", label: "S", kind: "enum", granularity: "" }],
      rows: [{ keys: ["web", "open"], values: { count: 2 } }, { keys: ["web", "done"], values: { count: 3 } }, { keys: ["phone", "done"], values: { count: 1 } }],
    }));
    expect(two.series).toEqual([{ name: "open", values: [2, null] }, { name: "done", values: [3, 1] }]);
    expect(shapeAnalysis(analysis({ rows: [], measures: [], totals: {} }))).toMatchObject({ categories: [], series: [], total: null });
  });
});

describe("a period the model names", () => {
  it("is mapped to the endpoints' vocabulary when it is a common near miss", () => {
    expect(period("this_year")).toBe("current_year");
    expect(period("Last Month")).toBe("previous_month");
    expect(period("last_90_days")).toBe("last_90_days");
    expect(period("")).toBeUndefined();
    expect(period(3)).toBeUndefined();
  });
});

describe("live data in a block", () => {
  it("queries as the reader, re-queries when a bound filter changes, and draws the result", async () => {
    const bodies: Record<string, unknown>[] = [];
    server.use(http.post("/platform/api/analysis/run", async ({ request }) => {
      const body = (await request.json()) as Record<string, unknown>;
      bodies.push(body);
      return HttpResponse.json(analysis(body["period"] === "last_30_days" ? { rows: [{ keys: ["web"], values: { count: 1 } }], totals: { count: 1 } } : {}));
    }));
    render(<AppearanceProvider><GenUiBlock streaming={false} code={`root = Stack([f, k, c])
$period = "last_90_days"
q = Query("run_analysis", {dataset: "order", dimensions: ["channel"], period: $period, filters: {status: ["OPEN", "DONE"]}}, {categories: [], series: [], total: 0})
f = Choice("Period", [{value: "last_30_days", label: "30 days"}, {value: "last_90_days", label: "90 days"}], $period)
k = Kpi("Orders", q.total)
c = BarChart("By channel", q.categories, q.series)`} /></AppearanceProvider>);
    await waitFor(() => expect(screen.getByTestId("insight-kpi-value")).toHaveTextContent("8"));
    expect(bodies[0]).toMatchObject({ resource_type: "order", dimensions: ["channel"], period: "last_90_days", filters: { status: "OPEN,DONE" }, limit: 12 });
    expect(screen.getByTestId("echarts")).toHaveTextContent("web|phone");
    await userEvent.click(screen.getByText("30 days"));
    await waitFor(() => expect(screen.getByTestId("insight-kpi-value")).toHaveTextContent("1"));
    expect(bodies.at(-1)).toMatchObject({ period: "last_30_days" });
  });

  it("lists records and places them, shaped for Table and Map", async () => {
    server.use(
      http.post("/platform/api/explorer/query", () => HttpResponse.json({ items: [{ id: "1", name: "Acme" }], total: 1, columns: ["name"], fields: [{ name: "name", label: "Name" }] })),
      http.get("/platform/api/maps/places", ({ request }) => {
        const url = new URL(request.url);
        return HttpResponse.json({ metric: { field: url.searchParams.get("metric") === "value" ? "lifetime_value" : "" },
          points: [{ city: "Berlin", country: "Germany", latitude: 52.5, longitude: 13.4, value: 900, rows: 4 }] });
      }),
    );
    await expect(toolProvider.list_records({ dataset: "customer", limit: 50 })).resolves.toEqual({
      rows: [{ id: "1", name: "Acme" }], total: 1, columns: [{ key: "name", label: "Name" }] });
    await expect(toolProvider.map_places({ dataset: "customer", metric: "value" })).resolves.toEqual({
      points: [{ name: "Berlin", description: "Germany", lat: 52.5, lon: 13.4, value: 900 }] });
    await expect(toolProvider.map_places({})).resolves.toMatchObject({ points: [{ value: 4 }] });
  });

  it("a failed query keeps the block drawn with its default", async () => {
    server.use(http.post("/platform/api/analysis/run", () => HttpResponse.json({ error: { message: "No access" } }, { status: 403 })));
    render(<AppearanceProvider><GenUiBlock streaming={false} code={`root = Stack([k])
q = Query("run_analysis", {dataset: "secret"}, {total: 0})
k = Kpi("Secret", q.total)`} /></AppearanceProvider>);
    await waitFor(() => expect(within(screen.getByTestId("genui-block")).getByTestId("insight-kpi-value")).toHaveTextContent("0"));
  });
});
