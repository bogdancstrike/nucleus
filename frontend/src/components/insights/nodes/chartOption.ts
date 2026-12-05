import { useAppearance } from "@/theme/AppearanceProvider";

import { formatValue, type ChartNode } from "../spec";
import { extraChartOption } from "./chartKinds";

type ChartTheme = ReturnType<typeof useAppearance>["chartTheme"];

export function chartOption(node: ChartNode, theme: ChartTheme): Record<string, unknown> {
  const format = (value: number) => formatValue(value, node.format, true);
  const extra = extraChartOption(node, theme as never, format);
  if (extra) return extra;
  const round = node.type === "pie" || node.type === "donut";
  const common = {
    color: node.series.length === 1 && !round ? [theme.accent] : theme.color,
    textStyle: theme.textStyle,
    tooltip: {
      ...theme.tooltip,
      trigger: round ? "item" : "axis",
      valueFormatter: format,
    },
    legend:
      node.series.length > 1 || round ? { ...theme.legend, bottom: 0 } : undefined,
    animationDuration: 400,
  };
  if (round) {
    const series = node.series[0];
    return {
      ...common,
      series: [
        {
          type: "pie",
          radius: node.type === "donut" ? ["50%", "72%"] : [0, "70%"],
          center: ["50%", "44%"],
          itemStyle: theme.pie.itemStyle,
          label: node.type === "donut" ? { show: true, position: "center", formatter: () => format(series?.values.reduce<number>((a, v) => a + (v ?? 0), 0) ?? 0), fontSize: 18, fontWeight: 700, color: theme.textStyle.color } : { show: false },
          data: node.categories.map((name, index) => ({ name, value: series?.values[index] ?? 0 })),
        },
      ],
    };
  }
  const horizontal = node.type === "bar" && node.horizontal;
  const category = {
    type: "category",
    data: node.categories,
    ...theme.categoryAxis,
    axisLabel: { ...theme.categoryAxis.axisLabel, hideOverlap: true },
  };
  const value = {
    type: "value",
    ...theme.valueAxis,
    axisLabel: { ...theme.valueAxis.axisLabel, formatter: format },
  };
  return {
    ...common,
    grid: { ...theme.grid, bottom: node.series.length > 1 ? 32 : 8 },
    xAxis: horizontal ? value : category,
    yAxis: horizontal ? category : value,
    series: node.series.map((series) => ({
      name: series.name,
      type: node.type === "bar" ? "bar" : "line",
      data: series.values,
      stack: node.stacked || (node.type === "bar" && node.series.length > 2) ? "total" : undefined,
      smooth: node.type !== "bar",
      showSymbol: false,
      barMaxWidth: 36,
      itemStyle: node.type === "bar" ? theme.bar.itemStyle : undefined,
      lineStyle: node.type !== "bar" ? theme.line.lineStyle : undefined,
      areaStyle: node.type === "area" ? { opacity: 0.18 } : undefined,
    })),
  };
}
