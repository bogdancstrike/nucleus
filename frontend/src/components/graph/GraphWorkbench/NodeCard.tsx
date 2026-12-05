/**
 * What a left click shows: the picked record, how connected it is, its
 * neighbours (each a click away), and what the page can do with it.
 */
import { CloseOutlined } from "@ant-design/icons";
import { Button, Space, Typography } from "antd";

import type { GraphNode } from "@/components/graph/ForceGraph";

import type { GraphAction } from "./NodeMenu";
import type { Workbench } from "./useWorkbench";

const { Text } = Typography;

export function NodeCard({
  w,
  node,
  byKey,
  actions,
  onPick,
  onClose,
}: {
  w: Workbench;
  node: GraphNode;
  byKey: Map<string, GraphNode>;
  actions: GraphAction[];
  onPick: (key: string) => void;
  onClose: () => void;
}) {
  const near = [...(w.near.get(node.key) ?? [])].map((key) => byKey.get(key)).filter((each): each is GraphNode => Boolean(each));
  return (
    <section className="nu-gw-card" aria-label={`About ${node.label}`} data-testid="graph-node-card">
      <header>
        <i style={{ background: node.color }} aria-hidden />
        <Text strong ellipsis={{ tooltip: node.label }}>{node.label}</Text>
        <Button type="text" icon={<CloseOutlined />} aria-label="Close" onClick={onClose} />
      </header>
      {node.title && node.title !== node.label && <Text type="secondary" className="nu-gw-card-sub">{node.title}</Text>}
      <Text type="secondary" className="nu-gw-card-sub">
        {near.length} {near.length === 1 ? "link" : "links"} on the picture
      </Text>
      {near.length > 0 && (
        <ul className="nu-gw-card-near">
          {near.slice(0, 8).map((other) => (
            <li key={other.key}>
              <button type="button" className="nu-link-button" onClick={() => onPick(other.key)}>
                <i style={{ background: other.color }} aria-hidden />
                {other.label}
              </button>
            </li>
          ))}
          {near.length > 8 && <li><Text type="secondary">and {near.length - 8} more</Text></li>}
        </ul>
      )}
      {actions.length > 0 && (
        <Space wrap size={6}>
          {actions.map((action, index) => (
            <Button key={action.key} type={index === 0 ? "primary" : "default"} icon={action.icon} onClick={action.onClick}>
              {action.label}
            </Button>
          ))}
        </Space>
      )}
    </section>
  );
}
