/**
 * ECharts options for the charts beyond bar/line/area/pie (§43).
 *
 * All of them read the same bound shape — categories × series — so each is
 * a different reading of it: a funnel or treemap takes the first series over
 * the categories, a heatmap and a sankey take series as the second dimension,
 * a scatter pairs the first two series, a radar draws one polygon per series.
 */
import { PAPER, SEMANTIC } from "@/theme/tokens";

import type { ChartNode } from "../spec";

type Theme = { color: string[]; accent: string; textStyle: Record<string, unknown>; tooltip: Record<string, unknown>;
  legend: Record<string, unknown>; categoryAxis: { axisLabel: Record<string, unknown> } & Record<string, unknown>;
  valueAxis: { axisLabel: Record<string, unknown> } & Record<string, unknown>; grid: Record<string, unknown> };

const pairs = (node: ChartNode) =>
  node.categories.map((name, index) => ({ name: name.replace(/_/g, " "), value: node.series[0]?.values[index] ?? 0 }));

type Build = (node: ChartNode, theme: Theme, format: (v: number) => string, base: Record<string, unknown>,
  item: Record<string, unknown>) => Record<string, unknown>;

const BUILDERS: Partial<Record<ChartNode["type"], Build>> = {
  funnel: (node, _theme, _format, base, item) => {
    return { ...base, tooltip: item, series: [{ type: "funnel", left: "6%", width: "88%", top: 8, bottom: 8, sort: "descending",
    gap: 2, label: { show: true, position: "inside", color: PAPER, fontSize: 11 }, data: pairs(node) }] };  },
  treemap: (node, _theme, _format, base, item) => {
    return { ...base, tooltip: item, series: [{ type: "treemap", roam: false, nodeClick: false, breadcrumb: { show: false },
    width: "100%", height: "100%", label: { show: true, fontSize: 11 }, itemStyle: { borderColor: "rgba(255,255,255,0.6)", gapWidth: 2, borderRadius: 4 },
    levels: [{ colorSaturation: [0.35, 0.6] }], data: pairs(node) }] };  },
  radar: (node, theme, _format, base, _item) => {
    const max = Math.max(1, ...node.series.flatMap((s) => s.values.map((v) => v ?? 0)));
  // Each measure is an axis; each category a polygon — so readers compare
  // channels across several measures at once. Measures are scaled per axis.
  const axes = node.series.map((s) => ({ name: s.name, max: Math.max(1, ...s.values.map((v) => v ?? 0)) * 1.1 }));
  return { ...base, tooltip: { ...theme.tooltip, trigger: "item" }, legend: { ...theme.legend, bottom: 0 },
    radar: { indicator: axes.length > 2 ? axes : node.categories.map((name) => ({ name, max: max * 1.1 })), radius: "62%", center: ["50%", "46%"],
      axisName: { color: theme.textStyle["color"] as string, fontSize: 11 } },
    series: [{ type: "radar", areaStyle: { opacity: 0.12 }, data: axes.length > 2
      ? node.categories.map((name, i) => ({ name, value: node.series.map((s) => s.values[i] ?? 0) }))
      : node.series.map((s) => ({ name: s.name, value: s.values.map((v) => v ?? 0) })) }] };  },
  heatmap: (node, theme, format, base, item) => {
    const data = node.series.flatMap((s, y) => s.values.map((v, x) => [x, y, v ?? 0]));
  const max = Math.max(1, ...data.map((d) => d[2] as number));
  return { ...base, tooltip: { ...item, formatter: (p: { value: number[] }) => `${node.categories[p.value[0]!]} · ${node.series[p.value[1]!]?.name}: ${format(p.value[2]!)}` },
    grid: { ...theme.grid, top: 8, bottom: 48, left: 96 },
    xAxis: { type: "category", data: node.categories, ...theme.categoryAxis, splitArea: { show: true } },
    yAxis: { type: "category", data: node.series.map((s) => s.name), ...theme.categoryAxis, splitArea: { show: true } },
    visualMap: { min: 0, max, calculable: false, orient: "horizontal", left: "center", bottom: 0, itemHeight: 120, itemWidth: 10,
      inRange: { color: ["rgba(99,102,241,0.08)", theme.accent] }, textStyle: theme.textStyle },
    series: [{ type: "heatmap", data, label: { show: node.categories.length <= 10, fontSize: 10 }, itemStyle: { borderRadius: 3, borderColor: "transparent", borderWidth: 2 } }] };  },
  scatter: (node, theme, format, base, item) => {
    const [xs, ys] = node.series;
  return { ...base, tooltip: { ...item, formatter: (p: { data: { name: string; value: number[] } }) => `${p.data.name}: ${format(p.data.value[0]!)} · ${format(p.data.value[1]!)}` },
    grid: { ...theme.grid, bottom: 28, left: 56 },
    xAxis: { type: "value", name: xs?.name, nameLocation: "middle", nameGap: 22, ...theme.valueAxis, axisLabel: { ...theme.valueAxis.axisLabel, formatter: format } },
    yAxis: { type: "value", name: ys?.name, ...theme.valueAxis, axisLabel: { ...theme.valueAxis.axisLabel, formatter: format } },
    series: [{ type: "scatter", symbolSize: 14, itemStyle: { color: theme.accent, opacity: 0.8 },
      label: { show: true, position: "right", formatter: "{b}", fontSize: 10 },
      data: node.categories.map((name, i) => ({ name, value: [xs?.values[i] ?? 0, ys?.values[i] ?? 0] })) }] };  },
  waterfall: (node, theme, format, base, _item) => {
    const values = node.series[0]?.values.map((v) => v ?? 0) ?? [];
  let running = 0;
  const offsets = values.map((v) => { const at = running; running += v; return Math.min(at, running); });
  return { ...base, tooltip: { ...theme.tooltip, trigger: "axis", formatter: (p: { name: string; dataIndex: number }[]) => `${p[0]?.name}: ${format(values[p[0]?.dataIndex ?? 0] ?? 0)}` },
    grid: { ...theme.grid, bottom: 8 },
    xAxis: { type: "category", data: [...node.categories, "Total"], ...theme.categoryAxis },
    yAxis: { type: "value", ...theme.valueAxis, axisLabel: { ...theme.valueAxis.axisLabel, formatter: format } },
    series: [
      { type: "bar", stack: "w", silent: true, itemStyle: { color: "transparent" }, data: [...offsets, 0] },
      { type: "bar", stack: "w", barMaxWidth: 36, itemStyle: { borderRadius: 4 }, data: [...values.map((v) => ({ value: Math.abs(v), itemStyle: { color: v < 0 ? SEMANTIC.danger : theme.accent } })), { value: running, itemStyle: { color: theme.color[1] ?? theme.accent } }] },
    ] };  },
  sankey: (node, theme, _format, base, item) => {
    const sources = node.categories.map((c) => `${c} `);
  const links = node.series.flatMap((s) => s.values.map((v, i) => ({ source: sources[i]!, target: s.name, value: v ?? 0 })).filter((l) => l.value > 0));
  return { ...base, tooltip: { ...item, trigger: "item" },
    series: [{ type: "sankey", left: 8, right: 96, top: 8, bottom: 8, nodeGap: 10, emphasis: { focus: "adjacency" },
      lineStyle: { color: "gradient", opacity: 0.35, curveness: 0.5 }, label: { fontSize: 11, color: theme.textStyle["color"] as string },
      data: [...sources.map((name) => ({ name })), ...node.series.map((s) => ({ name: s.name }))], links }] };  },
  calendar: (node, theme, format, base, item) => {
    const data = node.categories.map((day, i) => [day.slice(0, 10), node.series[0]?.values[i] ?? 0]);
  const days = data.map((d) => d[0] as string).filter(Boolean).sort();
  const max = Math.max(1, ...data.map((d) => d[1] as number));
  return { ...base, tooltip: { ...item, formatter: (p: { value: [string, number] }) => `${p.value[0]}: ${format(p.value[1])}` },
    visualMap: { show: false, min: 0, max, inRange: { color: ["rgba(99,102,241,0.08)", theme.accent] } },
    calendar: { range: [days[0], days[days.length - 1]], top: 24, left: 36, right: 8, cellSize: ["auto", 14],
      splitLine: { show: false }, itemStyle: { borderWidth: 2, borderColor: "transparent", color: "rgba(127,127,127,0.06)" },
      yearLabel: { show: false }, dayLabel: { color: theme.textStyle["color"] as string, fontSize: 10, firstDay: 1 },
      monthLabel: { color: theme.textStyle["color"] as string, fontSize: 10 } },
    series: [{ type: "heatmap", coordinateSystem: "calendar", data }] };  },
};

export function extraChartOption(node: ChartNode, theme: Theme, format: (v: number) => string): Record<string, unknown> | null {
  const build = BUILDERS[node.type];
  if (!build) return null;
  const base = { color: theme.color, textStyle: theme.textStyle, animationDuration: 400 };
  const item = { ...theme.tooltip, trigger: "item", valueFormatter: format };
  return build(node, theme, format, base, item);
}
