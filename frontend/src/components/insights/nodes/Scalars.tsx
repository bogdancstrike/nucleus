import ReactECharts from "echarts-for-react";
import { Typography } from "antd";
import { useMemo } from "react";

import { useAppearance } from "@/theme/AppearanceProvider";

import { formatValue, type GaugeNode, type SparklineNode } from "../spec";

const { Text } = Typography;

/** A dial for a share of a known total; a bullet for actual against target. */
export function GaugeBlock({ node }: { node: GaugeNode }) {
  const { chartTheme: theme } = useAppearance();
  const max = node.max ?? Math.max(node.target ?? 0, node.value ?? 0, 1) * 1.2;
  const share = Math.max(0, Math.min(1, (node.value ?? 0) / max));
  const option = useMemo(
    () => ({
      series: [{
        type: "gauge", startAngle: 210, endAngle: -30, min: 0, max, radius: "95%", center: ["50%", "60%"],
        progress: { show: true, width: 12, itemStyle: { color: theme.accent } },
        axisLine: { lineStyle: { width: 12, color: [[1, "rgba(127,127,127,0.16)"]] } },
        axisTick: { show: false }, splitLine: { show: false }, axisLabel: { show: false }, pointer: { show: false },
        anchor: { show: false }, title: { show: false },
        detail: { offsetCenter: [0, "8%"], fontSize: 22, fontWeight: 700, color: theme.textStyle.color,
                  formatter: () => formatValue(node.value, node.format, true) },
        data: [{ value: node.value ?? 0 }],
      }],
    }),
    [max, node.value, node.format, theme],
  );
  if (node.type === "bullet") {
    const target = node.target !== null ? Math.min(1, node.target / max) : null;
    const reached = node.target !== null && (node.value ?? 0) >= node.target;
    return (
      <div className="nx-in-bullet" data-testid="insight-bullet">
        <span className="nx-in-kpi-label">{node.label}</span>
        <span className="nx-in-kpi-value">{formatValue(node.value, node.format, true)}</span>
        <div className="nx-in-bullet-track" role="img" aria-label={`${node.label}: ${Math.round(share * 100)}% of scale`}>
          <i className={reached ? "is-reached" : undefined} style={{ width: `${share * 100}%` }} />
          {target !== null && <b style={{ left: `${target * 100}%` }} title="Target" />}
        </div>
        <Text type="secondary">
          {node.target !== null ? `Target ${formatValue(node.target, node.format, true)}` : ""}
          {node.hint ? ` · ${node.hint}` : ""}
        </Text>
      </div>
    );
  }
  return (
    <div className="nx-in-gauge" data-testid="insight-gauge">
      <span className="nx-in-kpi-label">{node.label}</span>
      <ReactECharts option={option} style={{ height: 150, width: "100%" }} notMerge lazyUpdate />
      <Text type="secondary">
        {`${Math.round(share * 100)}% of ${formatValue(max, node.format, true)}`}{node.hint ? ` · ${node.hint}` : ""}
      </Text>
    </div>
  );
}

/** A total with the small trend that led to it. */
export function Sparkline({ node }: { node: SparklineNode }) {
  const { chartTheme: theme } = useAppearance();
  const numbers = node.values.filter((v): v is number => v !== null);
  const total = numbers.reduce((sum, v) => sum + v, 0);
  const first = numbers[0] ?? 0;
  const last = numbers[numbers.length - 1] ?? 0;
  const change = first ? ((last - first) / Math.abs(first)) * 100 : null;
  const option = useMemo(
    () => ({
      grid: { left: 0, right: 0, top: 4, bottom: 0 },
      xAxis: { type: "category", show: false, data: node.categories, boundaryGap: false },
      yAxis: { type: "value", show: false, scale: true },
      tooltip: { ...theme.tooltip, trigger: "axis", valueFormatter: (v: number) => formatValue(v, node.format, true) },
      series: [{ type: "line", data: node.values, smooth: true, showSymbol: false, lineStyle: { width: 2, color: theme.accent },
                 areaStyle: { color: theme.accent, opacity: 0.12 } }],
    }),
    [node.categories, node.values, node.format, theme],
  );
  return (
    <div className="nx-in-kpi-body nx-in-spark" data-testid="insight-sparkline">
      <span className="nx-in-kpi-label">{node.label}</span>
      <span className="nx-in-kpi-value">{formatValue(total, node.format, true)}</span>
      {numbers.length > 1 && <ReactECharts option={option} style={{ height: 48, width: "100%" }} notMerge lazyUpdate />}
      <span className="nx-in-kpi-foot">
        {change !== null && (
          <span className={`nx-in-delta ${change >= 0 ? "is-up" : "is-down"}`}>
            {change >= 0 ? "▲" : "▼"} {Math.abs(change).toLocaleString(undefined, { maximumFractionDigits: 1 })}%
          </span>
        )}
        {node.hint && <Text type="secondary">{node.hint}</Text>}
      </span>
    </div>
  );
}
