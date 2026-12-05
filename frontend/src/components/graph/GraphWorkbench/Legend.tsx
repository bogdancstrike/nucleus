/** The groups on the picture, each a switch: press one to hide it, again to bring it back. */
import { Button } from "antd";

import type { GraphNode } from "@/components/graph/ForceGraph";

import type { Workbench } from "./useWorkbench";

export function Legend({ w, nodes, groupLabel }: { w: Workbench; nodes: GraphNode[]; groupLabel?: (group: string) => string }) {
  const groups = new Map<string, { color: string; count: number }>();
  for (const node of nodes) {
    if (!node.group) continue;
    const was = groups.get(node.group);
    groups.set(node.group, { color: was?.color ?? node.color, count: (was?.count ?? 0) + 1 });
  }
  if (groups.size < 2 && w.setAside === 0) return null;
  return (
    <div className="nu-gw-legend" aria-label="Groups">
      {[...groups].sort((a, b) => b[1].count - a[1].count).map(([group, { color, count }]) => {
        const off = w.hiddenGroups.has(group);
        return (
          <button
            key={group}
            type="button"
            className={`nu-gw-chip${off ? " is-off" : ""}`}
            aria-pressed={!off}
            onClick={() => w.toggleGroup(group)}
            title={off ? "Show this group" : "Hide this group"}
          >
            <i style={{ background: color }} aria-hidden />
            {groupLabel?.(group) ?? group}
            <span>{count}</span>
          </button>
        );
      })}
      {w.setAside > 0 && (
        <Button type="text" onClick={w.showAll} data-testid="graph-show-all">
          Show everything ({w.shown.length} of {nodes.length} shown)
        </Button>
      )}
    </div>
  );
}
