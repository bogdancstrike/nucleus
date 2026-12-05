/**
 * The tools a generated block may `Query()` — live data in an answer.
 *
 * OpenUI runs these in the browser (`toolProvider`), and each is one call to
 * the platform's own API *as the signed-in reader*: the same permission
 * checks, row scopes and field masks as the Explorer, Analytics and Map
 * pages. Nothing here can write. Results are shaped for OpenUI's dot-pluck
 * (`sales.categories`, `sales.series`, `rows.points`) so they drop straight
 * into the chart, table and map components.
 */
import { analysisApi, type AnalysisRequest, type AnalysisResult } from "@/api/analysis";
import { api } from "@/api/client";
import type { ToolSpec } from "@openuidev/react-lang";

type Args = Record<string, unknown>;

/** The named periods the analysis and map endpoints accept. */
export const PERIODS = ["today", "yesterday", "last_7_days", "last_30_days", "last_90_days", "last_180_days", "last_365_days",
  "current_month", "previous_month", "current_year", "previous_year"] as const;

/** What a model tends to write instead — mapped, so a near miss still draws. */
const PERIOD_SYNONYMS: Record<string, string> = {
  this_year: "current_year", year_to_date: "current_year", ytd: "current_year", this_month: "current_month",
  month_to_date: "current_month", last_month: "previous_month", last_year: "previous_year", last_week: "last_7_days",
  past_week: "last_7_days", past_month: "last_30_days", last_quarter: "last_90_days", past_year: "last_365_days",
};

export function period(value: unknown): string | undefined {
  if (typeof value !== "string" || !value) return undefined;
  const key = value.trim().toLowerCase().replace(/[\s-]+/g, "_");
  return PERIOD_SYNONYMS[key] ?? key;
}

const str = (v: unknown, fallback = ""): string => (typeof v === "string" ? v : fallback);
const num = (v: unknown, fallback: number): number => (typeof v === "number" && Number.isFinite(v) ? v : fallback);
const record = (v: unknown): Record<string, string> =>
  v && typeof v === "object" && !Array.isArray(v)
    ? Object.fromEntries(Object.entries(v as Args).map(([k, x]) => [k, Array.isArray(x) ? x.join(",") : String(x as string)]))
    : {};

/** An analysis as charts read it: categories from the first dimension, a series per measure (or per second-dimension value). */
export function shapeAnalysis(result: AnalysisResult) {
  const first = result.measures[0]?.key ?? "count";
  const categories = [...new Set(result.rows.map((r) => r.keys[0] ?? "All"))];
  const series = result.dimensions.length > 1
    ? [...new Set(result.rows.map((r) => r.keys[1] ?? ""))].map((name) => ({
        name, values: categories.map((c) => result.rows.find((r) => r.keys[0] === c && r.keys[1] === name)?.values[first] ?? null),
      }))
    : result.measures.map((m) => ({ name: m.label, values: categories.map((c) => result.rows.find((r) => r.keys[0] === c)?.values[m.key] ?? null) }));
  return {
    categories, series,
    items: result.rows.map((r) => ({ title: r.keys.join(" · ") || "All", value: r.values[first] ?? null })),
    total: result.totals[first] ?? null, matched: result.matched, description: result.description,
  };
}

async function runAnalysis(args: Args) {
  const request: AnalysisRequest = {
    resource_type: str(args["dataset"]),
    dimensions: Array.isArray(args["dimensions"]) ? (args["dimensions"] as AnalysisRequest["dimensions"]) : [],
    measures: Array.isArray(args["measures"]) ? (args["measures"] as AnalysisRequest["measures"]) : [{ aggregation: "count" }],
    filters: record(args["filters"]),
    limit: num(args["limit"], 12),
  };
  const named = period(args["period"]);
  if (named) request.period = named;
  return shapeAnalysis(await analysisApi.run(request));
}

async function listRecords(args: Args) {
  const result = await api.post<{ items: Args[]; total: number; columns: string[]; fields: { name: string; label?: string }[] }>(
    "/api/explorer/query", {
      resource_type: str(args["dataset"]), columns: Array.isArray(args["columns"]) ? args["columns"] : undefined,
      filters: record(args["filters"]), sort: str(args["sort"]) || undefined, order: str(args["order"], "desc"),
      page: 1, page_size: Math.min(20, num(args["limit"], 8)),
    });
  const labels = Object.fromEntries(result.fields.map((f) => [f.name, f.label ?? f.name]));
  return { rows: result.items, total: result.total, columns: result.columns.map((key) => ({ key, label: labels[key] ?? key })) };
}

async function mapPlaces(args: Args) {
  const result = await api.get<{ points: { city: string; country: string; latitude: number; longitude: number; value: number; rows: number }[]; metric: { field: string } }>(
    "/api/maps/places", { params: { dataset: str(args["dataset"], "customer"), metric: str(args["metric"]) || undefined, period: period(args["period"]) } });
  return { points: result.points.slice(0, 30).map((p) => ({ name: p.city, description: p.country, lat: p.latitude, lon: p.longitude,
    value: result.metric.field ? p.value : p.rows })) };
}

export const toolProvider = { run_analysis: runAnalysis, list_records: listRecords, map_places: mapPlaces };

const object = (properties: Args, required: string[] = []) => ({ type: "object", properties, required });

/** How the model is told about the tools (Data mode only — General mode cannot read records). */
export const TOOL_SPECS: ToolSpec[] = [
  { name: "run_analysis", description: "Group and measure one dataset, as the user.",
    inputSchema: object({ dataset: { type: "string" }, dimensions: { type: "array", description: "fields, or {field, granularity: day|week|month|quarter|year}" },
      measures: { type: "array", description: "[{aggregation: count|sum|avg|min|max, field?}]" }, period: { type: "string", enum: [...PERIODS] },
      filters: { type: "object", description: "{field: \"VALUE1,VALUE2\"}" }, limit: { type: "number" } }, ["dataset"]),
    outputSchema: object({ categories: { type: "array" }, series: { type: "array" }, items: { type: "array" }, total: { type: "number" }, matched: { type: "number" } }),
    annotations: { readOnlyHint: true } },
  { name: "list_records", description: "Records of one dataset, as the user.",
    inputSchema: object({ dataset: { type: "string" }, columns: { type: "array" }, sort: { type: "string" }, order: { type: "string" },
      filters: { type: "object" }, limit: { type: "number", description: "at most 20" } }, ["dataset"]),
    outputSchema: object({ rows: { type: "array" }, total: { type: "number" }, columns: { type: "array", description: "[{key, label}] for Table" } }),
    annotations: { readOnlyHint: true } },
  { name: "map_places", description: "Records folded by city with coordinates: customer, order, ticket, project, device.",
    inputSchema: object({ dataset: { type: "string" }, metric: { type: "string", description: "customer count|value|open_orders, order count|revenue, project count|budget, device count|errors|uptime" },
      period: { type: "string", enum: [...PERIODS] } }, ["dataset"]),
    outputSchema: object({ points: { type: "array", description: "[{name, description, lat, lon, value}] for Map / Places" } }),
    annotations: { readOnlyHint: true } },
];
