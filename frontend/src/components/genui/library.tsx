/**
 * The assistant's generative-UI library (OpenUI, https://github.com/thesysdev/openui).
 *
 * The model may answer with a fenced ```openui-lang program as well as prose;
 * `@openuidev/react-lang` parses it as it streams and draws it with these
 * components. Each one is a thin wrapper over the **insight registry** — the
 * same renderers, the same cleaning (`parseNode`) — so a chart the assistant
 * writes looks exactly like one on an Insights page, and nothing the model
 * writes reaches the DOM unchecked: props are validated by the zod schema
 * here, then again by `parseNode`, and links must be app paths.
 *
 * Arguments are positional in OpenUI Lang, so the order of each schema's keys
 * *is* the component's signature; the prompt (`prompt.ts`, generated from this file) is
 * what the model is told, and `prompt.test.ts` keeps it in step.
 */
import { createLibrary, defineComponent, tagSchemaId, useTriggerAction } from "@openuidev/react-lang";
import { z } from "zod/v4";

import { Block } from "@/components/insights/InsightView";
import { CHART_KINDS, RANKING_KINDS, parseNode } from "@/components/insights/spec";

import { mediaComponents } from "./media/components";

const format = z.enum(["number", "currency", "percent", "duration", "text"]).optional()
  .describe("How numbers read: number (default), currency, percent, duration (hours) or text");
const tone = z.enum(["info", "success", "warning", "danger"]);
const series = z.array(z.object({ name: z.string(), values: z.array(z.number().nullable()) }));
const item = z.object({ title: z.string(), value: z.union([z.number(), z.string()]).nullable().optional(),
  subtitle: z.string().optional(), status: tone.optional() });
const items = z.array(item);
const seriesItem = series.element;
// Named once in the prompt and referred to by name, rather than spelled out
// on every one of thirty signatures.
tagSchemaId(format.unwrap(), "Format");
tagSchemaId(tone, "Tone");
tagSchemaId(item, "Item");
tagSchemaId(seriesItem, "Series");

/** Draw one registry node from the model's props, through the same cleaning as a saved insight. */
function Node({ raw }: { raw: Record<string, unknown> }) {
  const node = parseNode({ width: "full", ...raw });
  if (!node || node.type === "section") return null;
  return <div className="nx-genui-node"><Block node={node} compact /></div>;
}

const CHART_NAMES: Record<(typeof CHART_KINDS)[number], [string, string]> = {
  bar: ["BarChart", "Compare categories; several series group (or stack) bars."],
  line: ["LineChart", "A trend over time; categories are the dates or periods in order."],
  area: ["AreaChart", "A trend over time with the volume shaded; good for totals."],
  pie: ["PieChart", "Share of a whole, at most 6 categories."],
  donut: ["DonutChart", "Share of a whole with the total in the middle, at most 6 categories."],
  funnel: ["FunnelChart", "Stages in order, largest first (e.g. pipeline steps)."],
  treemap: ["Treemap", "Share of a whole with many categories."],
  radar: ["RadarChart", "Each category as a polygon across 3+ series (one series per measure)."],
  heatmap: ["Heatmap", "Intensity over two dimensions: categories on x, one series per y row."],
  scatter: ["ScatterChart", "Relation between two measures: exactly two series (x then y), one point per category."],
  waterfall: ["WaterfallChart", "How parts add up to a total; negative values go down."],
  sankey: ["SankeyChart", "Flow from each category (source) to each series name (target), sized by value."],
  calendar: ["CalendarHeatmap", "Activity per day: categories are ISO dates (YYYY-MM-DD)."],
};

const charts = CHART_KINDS.map((kind) => {
  const [name, description] = CHART_NAMES[kind];
  return defineComponent({
    name, description,
    props: z.object({ title: z.string(), categories: z.array(z.string()), series, format }),
    component: ({ props }) => <Node raw={{ type: kind, title: props.title, format: props.format, data: { categories: props.categories, series: props.series } }} />,
  });
});

const RANKING_NAMES: Record<(typeof RANKING_KINDS)[number], [string, string]> = {
  leaderboard: ["Leaderboard", "Ranked items with bars, first place marked."],
  stat_group: ["StatGroup", "A row of up to 6 small numbers, one per item."],
  status_grid: ["StatusGrid", "Tiles per status with counts; status colours the tile."],
  badges: ["Badges", "Items as tags with counts."],
  key_value: ["KeyValue", "Facts as label: value pairs."],
};

const rankings = RANKING_KINDS.map((kind) => {
  const [name, description] = RANKING_NAMES[kind];
  return defineComponent({
    name, description,
    props: z.object({ title: z.string(), items, format }),
    component: ({ props }) => <Node raw={{ type: kind, title: props.title, format: props.format, data: { items: props.items } }} />,
  });
});

const Stack = defineComponent({
  name: "Stack", description: "The root: children one under another.",
  props: z.object({ children: z.array(z.any()) }),
  component: ({ props, renderNode }) => <div className="nx-genui">{renderNode(props.children)}</div>,
});

const Grid = defineComponent({
  name: "Grid", description: "Children side by side in 2-4 columns (KPIs in 3, charts in 2); wraps on a phone.",
  props: z.object({ children: z.array(z.any()), columns: z.number().optional() }),
  component: ({ props, renderNode }) => (
    <div className="nx-genui-grid" style={{ ["--cols" as string]: Math.min(4, Math.max(1, props.columns ?? 2)) }}>
      {renderNode(props.children)}
    </div>
  ),
});

const scalars = [
  defineComponent({
    name: "Kpi", description: "One headline number; delta is the % change against the previous period.",
    props: z.object({ label: z.string(), value: z.union([z.number(), z.string()]).nullable(), format, delta: z.number().optional(), hint: z.string().optional() }),
    component: ({ props }) => <Node raw={{ type: "kpi", label: props.label, format: props.format, hint: props.hint, data: { value: props.value, delta: props.delta } }} />,
  }),
  defineComponent({
    name: "Progress", description: "Progress towards a known total.",
    props: z.object({ label: z.string(), value: z.number(), max: z.number(), format, hint: z.string().optional() }),
    component: ({ props }) => <Node raw={{ type: "progress", ...props, data: { value: props.value } }} />,
  }),
  defineComponent({
    name: "Gauge", description: "A dial: a value on a 0..max scale.",
    props: z.object({ label: z.string(), value: z.number(), max: z.number(), format, hint: z.string().optional() }),
    component: ({ props }) => <Node raw={{ type: "gauge", ...props, data: { value: props.value } }} />,
  }),
  defineComponent({
    name: "Bullet", description: "Actual against a target.",
    props: z.object({ label: z.string(), value: z.number(), target: z.number(), max: z.number().optional(), format }),
    component: ({ props }) => <Node raw={{ type: "bullet", ...props, data: { value: props.value } }} />,
  }),
  defineComponent({
    name: "Sparkline", description: "A total with its small trend; values in time order, labels optional.",
    props: z.object({ label: z.string(), values: z.array(z.number().nullable()), labels: z.array(z.string()).optional(), format, hint: z.string().optional() }),
    component: ({ props }) => <Node raw={{ type: "sparkline", label: props.label, format: props.format, hint: props.hint,
      data: { categories: props.labels ?? props.values.map((_, i) => String(i + 1)), series: [{ values: props.values }] } }} />,
  }),
];

const lists = [
  defineComponent({
    name: "Table", description: "Rows with named columns; mark numeric columns so they align right.",
    props: z.object({ title: z.string(), columns: z.array(z.object({ key: z.string(), label: z.string(), numeric: z.boolean().optional() })), rows: z.array(z.record(z.string(), z.any())) }),
    component: ({ props }) => <Node raw={{ type: "table", title: props.title, data: { columns: props.columns, rows: props.rows } }} />,
  }),
  defineComponent({
    name: "Comparison", description: "Categories side by side with proportional bars.",
    props: z.object({ title: z.string(), items: z.array(z.object({ label: z.string(), value: z.number().nullable() })), format }),
    component: ({ props }) => <Node raw={{ type: "comparison", title: props.title, format: props.format, data: { items: props.items } }} />,
  }),
  defineComponent({
    name: "List", description: "Records or things, each with an optional subtitle, value and app link (href starting with /).",
    props: z.object({ title: z.string(), items: z.array(z.object({ title: z.string(), subtitle: z.string().optional(), value: z.union([z.number(), z.string()]).optional(), href: z.string().optional() })) }),
    component: ({ props }) => <Node raw={{ type: "list", title: props.title, data: { items: props.items } }} />,
  }),
  defineComponent({
    name: "Timeline", description: "Dated events in order.",
    props: z.object({ title: z.string(), events: z.array(z.object({ date: z.string(), title: z.string(), text: z.string().optional(), tone: tone.optional() })) }),
    component: ({ props }) => <Node raw={{ type: "timeline", title: props.title, data: { events: props.events } }} />,
  }),
];

const prose = [
  defineComponent({
    name: "Callout", description: "A highlighted note: info, success, warning or danger.",
    props: z.object({ tone, title: z.string(), text: z.string() }),
    component: ({ props }) => <Node raw={{ type: "callout", ...props }} />,
  }),
  defineComponent({
    name: "Steps", description: "A recommended plan; status is done, current or todo.",
    props: z.object({ title: z.string(), items: z.array(z.object({ title: z.string(), text: z.string().optional(), status: z.enum(["done", "current", "todo"]).optional() })) }),
    component: ({ props }) => <Node raw={{ type: "steps", title: props.title, data: { items: props.items } }} />,
  }),
  defineComponent({
    name: "Quote", description: "One sentence worth pulling out, with an optional source.",
    props: z.object({ text: z.string(), source: z.string().optional() }),
    component: ({ props }) => <Node raw={{ type: "quote", text: props.text, title: props.source }} />,
  }),
  defineComponent({
    name: "FollowUps", description: "2-4 short follow-up questions the user can click to ask next.",
    props: z.object({ questions: z.array(z.string()) }),
    component: function FollowUps({ props }) {
      const ask = useTriggerAction();
      return (
        <div className="nx-genui-followups" data-testid="genui-followups">
          {props.questions.slice(0, 4).map((question) => (
            <button key={question} type="button" className="nx-genui-chip" onClick={() => void ask(question)}>{question}</button>
          ))}
        </div>
      );
    },
  }),
];

export const genuiLibrary = createLibrary({
  root: "Stack",
  componentGroups: [
    { name: "Layout", components: ["Stack", "Grid"] },
    { name: "Numbers", components: scalars.map((c) => c.name) },
    { name: "Charts", components: charts.map((c) => c.name) },
    { name: "Rankings and lists", components: [...rankings, ...lists].map((c) => c.name) },
    { name: "Places and pictures", components: mediaComponents.map((c) => c.name) },
    { name: "Narrative", components: prose.map((c) => c.name) },
  ],
  components: [Stack, Grid, ...scalars, ...charts, ...rankings, ...lists, ...mediaComponents, ...prose],
});

/** Everything the library draws, by name — the documentation and the tests read it. */
export const GENUI_COMPONENTS = Object.keys(genuiLibrary.components);
