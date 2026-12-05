import { Steps, Tag } from "antd";

import { formatValue, type RankingNode, type StepsNode, type Tone } from "../spec";

const TONE_COLOR: Record<Tone, string> = { info: "blue", success: "green", warning: "gold", danger: "red" };
const pretty = (title: string) => title.replace(/_/g, " ");

/** Ranked categories, first place marked. */
function Leaderboard({ node }: { node: RankingNode }) {
  const top = Math.max(1, ...node.items.map((i) => (typeof i.value === "number" ? Math.abs(i.value) : 0)));
  return (
    <ol className="nx-in-board">
      {node.items.map((item, index) => (
        <li key={index} className={index < 3 ? `is-top is-${index + 1}` : undefined}>
          <span className="nx-in-board-rank">{index + 1}</span>
          <span className="nx-in-board-name">
            {pretty(item.title)}
            <span className="nx-in-board-bar"><i style={{ width: `${(typeof item.value === "number" ? Math.abs(item.value) / top : 0) * 100}%` }} /></span>
          </span>
          <span className="nx-in-board-value">{formatValue(item.value, node.format, true)}</span>
        </li>
      ))}
    </ol>
  );
}

function StatGroup({ node }: { node: RankingNode }) {
  return (
    <div className="nx-in-stats">
      {node.items.slice(0, 8).map((item, index) => (
        <div key={index} className="nx-in-stat">
          <span className="nx-in-stat-value">{formatValue(item.value, node.format, true)}</span>
          <span className="nx-in-stat-label">{pretty(item.title)}</span>
        </div>
      ))}
    </div>
  );
}

function StatusGrid({ node }: { node: RankingNode }) {
  return (
    <div className="nx-in-tiles">
      {node.items.map((item, index) => (
        <div key={index} className={`nx-in-tile is-${item.status ?? "info"}`}>
          <span className="nx-in-tile-value">{formatValue(item.value, node.format, true)}</span>
          <span className="nx-in-tile-label">{pretty(item.title)}</span>
        </div>
      ))}
    </div>
  );
}

function Badges({ node }: { node: RankingNode }) {
  return (
    <div className="nx-in-badges">
      {node.items.map((item, index) => (
        <Tag key={index} color={item.status ? TONE_COLOR[item.status] : undefined} bordered={false}>
          {pretty(item.title)}
          {item.value !== null && <b>{formatValue(item.value, node.format, true)}</b>}
        </Tag>
      ))}
    </div>
  );
}

function KeyValue({ node }: { node: RankingNode }) {
  return (
    <dl className="nx-in-kv">
      {node.items.map((item, index) => (
        <div key={index}>
          <dt>{pretty(item.title)}</dt>
          <dd>{formatValue(item.value, node.format)}</dd>
        </div>
      ))}
    </dl>
  );
}

export function Ranking({ node }: { node: RankingNode }) {
  if (!node.items.length) return <span className="nx-in-empty">No records match.</span>;
  const body = { leaderboard: Leaderboard, stat_group: StatGroup, status_grid: StatusGrid, badges: Badges, key_value: KeyValue }[node.type];
  const Body = body;
  return <div data-testid={`insight-${node.type}`}><Body node={node} /></div>;
}

export function StepsBlock({ node }: { node: StepsNode }) {
  const current = node.items.findIndex((i) => i.status === "current");
  return (
    <Steps
      direction="vertical"
      size="small"
      current={current < 0 ? node.items.filter((i) => i.status === "done").length : current}
      items={node.items.map((i) => ({ title: i.title, description: i.text, status: i.status === "done" ? "finish" : i.status === "current" ? "process" : "wait" }))}
      data-testid="insight-steps"
    />
  );
}
