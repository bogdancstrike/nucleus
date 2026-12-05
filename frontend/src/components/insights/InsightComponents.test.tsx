/* eslint-disable @typescript-eslint/no-unsafe-call, @typescript-eslint/no-unused-expressions */
/**
 * Every component of the insight registry draws from its bound data (§43).
 *
 * One spec per kind, in the shape the server binds it, through `InsightView`
 * — so a kind added to the registry without a renderer, or a renderer that
 * reads the wrong field, fails here. ECharts is stubbed to keep each option;
 * the option is what decides whether a heatmap is a heatmap.
 */
import { render, screen, within } from "@testing-library/react";
import { describe, expect, it, vi } from "vitest";

import { AppearanceProvider } from "@/theme/AppearanceProvider";

import { InsightView } from "./InsightView";
import { chartOption } from "./nodes/chartOption";
import { parseNode, type ChartNode } from "./spec";

const options: Record<string, unknown>[] = [];
vi.mock("echarts-for-react", () => ({
  default: ({ option }: { option: Record<string, unknown> }) => {
    options.push(option);
    return <div data-testid="echarts" />;
  },
}));

const chartData = { categories: ["web", "phone", "partner"], series: [{ name: "Orders", values: [30, 20, -5] }, { name: "Revenue", values: [300, 150, 40] }] };
const items = [{ title: "delivered", value: 40, status: "success" }, { title: "pending", value: 12, status: "warning" }, { title: "lost", value: 2, status: "danger" }, { title: "other", value: 1 }];
const CHARTS = ["bar", "line", "area", "pie", "donut", "funnel", "treemap", "radar", "heatmap", "scatter", "waterfall", "sankey", "calendar"];
const RANKINGS = ["leaderboard", "stat_group", "status_grid", "badges", "key_value"];

const blocks = [
  { type: "kpi", label: "Orders", data: { value: 42, delta: -3 } },
  { type: "progress", label: "Towards goal", max: 100, data: { value: 40 } },
  { type: "gauge", label: "Score", max: 10, data: { value: 7 }, hint: "of ten" },
  { type: "bullet", label: "Revenue", target: 80, max: 100, data: { value: 90 } },
  { type: "bullet", label: "No target", data: { value: 5 } },
  { type: "sparkline", label: "Trend", hint: "monthly", data: { categories: ["a", "b", "c"], series: [{ values: [1, 2, 4] }] } },
  ...CHARTS.map((type) => ({ type, title: `A ${type}`, data: type === "calendar" ? { categories: ["2026-01-01", "2026-01-02"], series: [{ name: "n", values: [1, 3] }] } : chartData })),
  ...RANKINGS.map((type) => ({ type, title: `A ${type}`, data: { items } })),
  { type: "steps", title: "Plan", data: { items: [{ title: "Ask", status: "done" }, { title: "Refine", status: "current", text: "now" }, { title: "Share", status: "?" }] } },
  { type: "quote", text: "Pulled out.", title: "Someone" },
  { type: "divider", title: "Records" },
  { type: "markdown", text: "**Tip**" },
];

describe("every insight component", () => {
  it("draws all thirty-plus kinds from their bound data", () => {
    options.length = 0;
    render(<AppearanceProvider><InsightView blocks={blocks} /></AppearanceProvider>);
    const nodes = screen.getAllByTestId("insight-node");
    expect(nodes.map((n) => n.dataset["type"])).toEqual(blocks.map((b) => b.type));
    expect(screen.getByTestId("insight-gauge")).toHaveTextContent("70% of 10");
    expect(screen.getAllByTestId("insight-bullet")[0]).toHaveTextContent("Target 80");
    expect(screen.getByTestId("insight-sparkline")).toHaveTextContent("7");
    expect(screen.getByTestId("insight-sparkline")).toHaveTextContent("▲ 300%");
    const board = screen.getByTestId("insight-leaderboard");
    expect(within(board).getAllByRole("listitem")[0]).toHaveTextContent("1delivered40");
    expect(screen.getByTestId("insight-status_grid").querySelectorAll(".nx-in-tile.is-danger")).toHaveLength(1);
    expect(screen.getByTestId("insight-badges")).toHaveTextContent("pending12");
    expect(screen.getByTestId("insight-key_value")).toHaveTextContent("lost2");
    expect(screen.getByTestId("insight-stat_group")).toHaveTextContent("40delivered");
    expect(screen.getByText("Pulled out.")).toBeInTheDocument();
    expect(screen.getByRole("separator")).toHaveTextContent("Records");
    // Every chart, sparkline and gauge reached ECharts, each in its own series type.
    const types = options.map((o) => ((o["series"] as { type: string }[] | undefined)?.[0]?.type));
    for (const type of ["gauge", "line", "bar", "pie", "funnel", "treemap", "radar", "heatmap", "scatter", "sankey"]) {
      expect(types).toContain(type);
    }
  });

  it("each chart option formats its numbers and tooltips", () => {
    const theme = { color: ["#111", "#222"], accent: "#333", textStyle: { color: "#444" }, tooltip: {}, legend: {},
      categoryAxis: { axisLabel: {} }, valueAxis: { axisLabel: {} }, grid: {}, pie: { itemStyle: {} }, bar: { itemStyle: {} }, line: { lineStyle: {} } };
    for (const type of CHARTS) {
      const node = parseNode({ type, data: type === "calendar" ? { categories: ["2026-01-01"], series: [{ values: [2] }] } : chartData, format: "currency" }) as ChartNode;
      const option = chartOption(node, theme as never) as Record<string, any>;
      const tip = option["tooltip"];
      tip?.valueFormatter?.(1234);
      if (typeof tip?.formatter === "function") {
        tip.formatter(type === "heatmap" ? { value: [0, 0, 5] } : type === "scatter" ? { data: { name: "web", value: [1, 2] } }
          : type === "calendar" ? { value: ["2026-01-01", 2] } : [{ name: "web", dataIndex: 0 }]);
      }
      option["series"]?.[0]?.label?.formatter instanceof Function && option["series"][0].label.formatter();
      option["xAxis"]?.axisLabel?.formatter?.(10);
      expect(option["series"], type).toBeTruthy();
    }
    const waterfall = chartOption(parseNode({ type: "waterfall", data: chartData }) as ChartNode, theme as never) as Record<string, any>;
    expect(waterfall["xAxis"].data).toEqual(["web", "phone", "partner", "Total"]);
    const sankey = chartOption(parseNode({ type: "sankey", data: chartData }) as ChartNode, theme as never) as Record<string, any>;
    expect(sankey["series"][0].links.every((l: { value: number }) => l.value > 0)).toBe(true);
  });

  it("skips what it cannot draw and says when a ranking is empty", () => {
    expect(parseNode({ type: "quote", text: "" })).toBeNull();
    expect(parseNode({ type: "funnel" })).toMatchObject({ categories: [], series: [] });
    expect(parseNode({ type: "steps", data: { items: [{ title: "x", status: "weird" }] } })).toMatchObject({ items: [{ status: "todo" }] });
    render(<AppearanceProvider><InsightView blocks={[{ type: "badges", title: "None", data: { items: [] } }]} /></AppearanceProvider>);
    expect(screen.getByText("No records match.")).toBeInTheDocument();
  });

  it("links a table row only to an app path, like every other link", () => {
    const rows = ["javascript:alert(1)", "https://evil.example", "//evil.example", "/tickets/7"]
      .map((href, i) => ({ name: `r${i}`, href }));
    const node = parseNode({ type: "table", data: { columns: [{ key: "name", label: "Name" }], rows } });
    expect(node).toMatchObject({ rows: [{ href: undefined }, { href: undefined }, { href: undefined }, { href: "/tickets/7" }] });
  });
});
