/**
 * The insight node types (§43): what each registry component carries once its
 * data is bound. `spec.ts` turns untrusted JSON into these; the renderers in
 * `registry.tsx` only ever see them.
 */

export type Width = "full" | "half" | "third";
export type Format = "number" | "currency" | "percent" | "duration" | "text";
export type Tone = "info" | "success" | "warning" | "danger";

export interface Base {
  width: Width;
  title?: string;
  /** A query the server could not run for this viewer — shown in place. */
  error?: string;
}

export interface KpiNode extends Base {
  type: "kpi";
  label: string;
  format: Format;
  hint?: string;
  value: number | string | null;
  previous?: number | null;
  delta?: number | null;
  path?: string;
}
/** Drawn from categories × series (§43). */
export const CHART_KINDS = [
  "bar", "line", "area", "pie", "donut", "funnel", "treemap", "radar", "heatmap", "scatter", "waterfall",
  "sankey", "calendar",
] as const;
export type ChartKind = (typeof CHART_KINDS)[number];

export interface ChartNode extends Base {
  type: ChartKind;
  format: Format;
  stacked?: boolean;
  horizontal?: boolean;
  categories: string[];
  series: { name: string; values: (number | null)[] }[];
  path?: string;
}
export interface TableNode extends Base {
  type: "table";
  columns: { key: string; label: string; numeric?: boolean }[];
  rows: Record<string, unknown>[];
}
export interface ListNode extends Base {
  type: "list";
  items: { title: string; subtitle?: string; value?: number | string | null; status?: string | null; href?: string }[];
}
export interface MarkdownNode extends Base {
  type: "markdown";
  text: string;
}
export interface CalloutNode extends Base {
  type: "callout";
  tone: Tone;
  text: string;
}
export interface ProgressNode extends Base {
  type: "progress";
  label: string;
  format: Format;
  hint?: string;
  value: number | null;
  max: number | null;
}
export interface ComparisonNode extends Base {
  type: "comparison";
  format: Format;
  items: { label: string; value: number | null }[];
}
export interface TimelineNode extends Base {
  type: "timeline";
  events: { date: string; title: string; text?: string; tone?: Tone | null; href?: string }[];
}
export interface GaugeNode extends Base {
  type: "gauge" | "bullet";
  label: string;
  format: Format;
  hint?: string;
  value: number | null;
  max: number | null;
  target: number | null;
}
export interface SparklineNode extends Base {
  type: "sparkline";
  label: string;
  format: Format;
  hint?: string;
  categories: string[];
  values: (number | null)[];
}
/** Labelled items with a value, drawn as a ranking (§43). */
export const RANKING_KINDS = ["leaderboard", "stat_group", "status_grid", "badges", "key_value"] as const;
export type RankingKind = (typeof RANKING_KINDS)[number];
export interface RankingNode extends Base {
  type: RankingKind;
  format: Format;
  items: { title: string; subtitle?: string; value: number | string | null; status?: Tone | null }[];
}
export interface StepsNode extends Base {
  type: "steps";
  items: { title: string; text?: string; status: "done" | "current" | "todo" }[];
}
interface QuoteNode extends Base {
  type: "quote";
  text: string;
}
interface DividerNode extends Base {
  type: "divider";
}
interface SectionNode extends Base {
  type: "section";
  blocks: InsightNode[];
}

/** Places as pins — records folded by city, or points written by hand. */
export interface MapNode extends Base {
  type: "map";
  format: Format;
  measure?: string;
  points: { name: string; subtitle?: string; lat: number; lon: number; value: number | null }[];
  unplaced: number;
}

export type InsightNode =
  | KpiNode
  | ChartNode
  | TableNode
  | ListNode
  | MarkdownNode
  | CalloutNode
  | ProgressNode
  | ComparisonNode
  | TimelineNode
  | GaugeNode
  | SparklineNode
  | RankingNode
  | StepsNode
  | MapNode
  | QuoteNode
  | DividerNode
  | SectionNode;
