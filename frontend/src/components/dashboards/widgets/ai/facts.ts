/**
 * What the AI briefing reads: the numbers the other widgets already drew.
 *
 * Taken from the query cache — the very answers those widgets fetched through
 * the endpoints that own them, under this reader's permissions — so the
 * briefing costs no second read and can say nothing the reader cannot see.
 */
import type { QueryClient } from "@tanstack/react-query";

import type { AnalysisResult } from "@/api/analysis";
import type { WidgetFact } from "@/api/aiWidgets";
import type { DashboardWidget } from "@/api/dashboards";
import type { ExplorerInsights } from "@/api/explorer";
import { queryKeys } from "@/lib/queryKeys";

const AI = new Set(["AI_BRIEF", "AI_CHART", "AI_ASK"]);

function latest<T>(client: QueryClient, key: readonly unknown[]): T | undefined {
  return client.getQueriesData<T>({ queryKey: key }).map(([, data]) => data).find((data) => data !== undefined);
}

/** A number's unit, said beside its label so "66.8" reads as a percentage and not a count. */
const unit = (format: string | undefined) => (format && format !== "number" ? ` (${format})` : "");

function fromAnalysis(result: AnalysisResult): Pick<WidgetFact, "description" | "total" | "rows"> {
  const first = result.measures[0]?.key ?? "count";
  return {
    description: `${result.description}${unit(result.measures[0]?.format)}`,
    total: result.totals[first] ?? null,
    rows: result.rows.slice(0, 20).map((row) => ({ label: row.keys.join(" · ") || "All", values: row.values })),
  };
}

function fromInsights(result: ExplorerInsights): Pick<WidgetFact, "total" | "rows"> {
  return {
    total: result.total,
    rows: result.metrics.slice(0, 8).map((metric) => ({
      label: `${metric.label}${unit(metric.format)}`,
      values: { [metric.key]: metric.value },
    })),
  };
}

/** One fact per drawn widget that has numbers in the cache; the AI widgets themselves are left out. */
export function widgetFacts(client: QueryClient, widgets: DashboardWidget[]): WidgetFact[] {
  const facts: WidgetFact[] = [];
  for (const widget of widgets) {
    if (AI.has(widget.kind)) continue;
    const analysis = latest<AnalysisResult>(client, queryKeys.analysis("widget", widget.id));
    const insights = widget.config.entity
      ? latest<ExplorerInsights>(client, queryKeys.entityInsights(widget.config.entity, undefined, widget.config.filters))
      : undefined;
    const numbers = analysis ? fromAnalysis(analysis) : insights ? fromInsights(insights) : undefined;
    if (numbers) facts.push({ title: widget.title, kind: widget.kind, ...numbers });
  }
  return facts;
}
