/**
 * The insight UI-spec registry: which component draws each node type (§43).
 *
 * Keyed on the node's `type`, so a component the spec grows without an entry
 * here fails to compile rather than leaving an empty card. Sections are not
 * here: they hold other nodes and are drawn by `InsightView`'s `Block`.
 */

import { MiniMarkdown } from "@/components/knowledge/MiniMarkdown";

import { Chart } from "./nodes/Chart";
import { Comparison } from "./nodes/Comparison";
import { DataList } from "./nodes/DataList";
import { DataTable } from "./nodes/DataTable";
import { Kpi } from "./nodes/Kpi";
import { MapBlock } from "./nodes/MapBlock";
import { ProgressBlock } from "./nodes/ProgressBlock";
import { TimelineBlock } from "./nodes/TimelineBlock";
import { Ranking, StepsBlock } from "./nodes/Rankings";
import { GaugeBlock, Sparkline } from "./nodes/Scalars";
import type { ChartKind, InsightNode } from "./spec";

type Drawn = Exclude<InsightNode, { type: "section" }>;

/** The node whose `type` admits `T` — a chart node declares four types at once. */
type NodeOf<T extends Drawn["type"]> = Drawn extends infer N
  ? N extends { type: infer K }
    ? T extends K
      ? N
      : never
    : never
  : never;

type NodeBody<T extends Drawn["type"]> = (props: {
  node: NodeOf<T>;
  compact: boolean;
}) => JSX.Element;

type Registry = { [T in Drawn["type"]]: NodeBody<T> };

const chart: NodeBody<ChartKind> = ({ node, compact }) => (
  <Chart node={node} height={compact ? 180 : 240} />
);

export const NODE_BODIES: Registry = {
  kpi: ({ node }) => <Kpi node={node} />,
  bar: chart,
  line: chart,
  area: chart,
  pie: chart,
  donut: chart,
  funnel: chart,
  treemap: chart,
  radar: chart,
  heatmap: chart,
  scatter: chart,
  waterfall: chart,
  sankey: chart,
  calendar: chart,
  gauge: ({ node }) => <GaugeBlock node={node} />,
  bullet: ({ node }) => <GaugeBlock node={node} />,
  sparkline: ({ node }) => <Sparkline node={node} />,
  leaderboard: ({ node }) => <Ranking node={node} />,
  stat_group: ({ node }) => <Ranking node={node} />,
  status_grid: ({ node }) => <Ranking node={node} />,
  badges: ({ node }) => <Ranking node={node} />,
  key_value: ({ node }) => <Ranking node={node} />,
  steps: ({ node }) => <StepsBlock node={node} />,
  quote: ({ node }) => (
    <blockquote className="nx-in-quote">
      <MiniMarkdown text={node.text} />
      {node.title && <cite>{node.title}</cite>}
    </blockquote>
  ),
  divider: ({ node }) => <div className="nx-in-divider" role="separator">{node.title && <span>{node.title}</span>}</div>,
  table: ({ node }) => <DataTable node={node} />,
  list: ({ node }) => <DataList node={node} />,
  markdown: ({ node }) => <MiniMarkdown text={node.text} className="nx-in-md" />,
  callout: ({ node }) => (
    <div className={`nx-in-callout is-${node.tone}`} role="note">
      {node.title && <strong>{node.title}</strong>}
      <MiniMarkdown text={node.text} />
    </div>
  ),
  progress: ({ node }) => <ProgressBlock node={node} />,
  comparison: ({ node }) => <Comparison node={node} />,
  timeline: ({ node }) => <TimelineBlock node={node} />,
  map: ({ node }) => <MapBlock node={node} />,
};

/** The body of one drawn node, from the registry. */
export function NodeBody({ node, compact }: { node: Drawn; compact: boolean }) {
  const Body = NODE_BODIES[node.type] as NodeBody<Drawn["type"]>;
  return <Body node={node} compact={compact} />;
}
