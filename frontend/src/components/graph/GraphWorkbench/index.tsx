/**
 * A graph to work with, not only to look at (§50) — the views, ordering,
 * settings, reset, search, legend, menus and full screen around `ForceGraph`.
 *
 * * **Views**: organic, clusters, radial, tree and circle, with an order for
 *   the placed ones. Kept in the address (`?gview=&gorder=`), so Back and a
 *   pasted link return to the same picture.
 * * **Left click** picks a node and opens its card; **double click** opens it;
 *   **right click** (or the menu key) opens a menu with the page's own actions
 *   for that record and the picture's — centre, neighbours only, pin, hide.
 *   Right click on the background: fit, lay out again, unpin, show hidden,
 *   save a picture.
 * * **Settings** — names, size, spacing, link names, arrows, pinning, hover —
 *   are kept on this device for every graph.
 * * **Reset** puts back everything hidden, drops the pins and lays it out again.
 *
 * The page gives it nodes and links, and optionally `actions` per node and a
 * `groupLabel` for the legend; everything else is the workbench's.
 */
import { App, Grid } from "antd";
import { useCallback, useEffect, useMemo, useRef, useState } from "react";

import { ForceGraph, type GraphLink, type GraphNode, type GraphView } from "@/components/graph/ForceGraph";
import { useEscapeToClose } from "@/hooks/useEscapeToClose";
import "@/styles/graph.css";

import { Legend } from "./Legend";
import { NodeCard } from "./NodeCard";
import { NodeMenu, type GraphAction } from "./NodeMenu";
import { Toolbar } from "./Toolbar";
import { useWorkbench } from "./useWorkbench";

export type { GraphAction } from "./NodeMenu";

export interface GraphWorkbenchProps {
  nodes: GraphNode[];
  links: GraphLink[];
  description: string;
  height?: number;
  charge?: number;
  highlighted?: string | null;
  spotlight?: string[] | null;
  /** What the page can do with one node; the first is also the card's main button. */
  actions?: (key: string) => GraphAction[];
  /** The legend's name for a group key. */
  groupLabel?: (group: string) => string;
  /** Told when the picked node changes, for a page that shows more about it. */
  onSelect?: (key: string | null) => void;
  /** Double click. Defaults to the first action. */
  onOpen?: (key: string) => void;
  /** URL parameter prefix, for a page with two graphs. */
  prefix?: string;
  initialView?: GraphView;
  /** Name of the picture file. */
  fileName?: string;
  /** Hide the built-in card, for a page that shows the picked node itself. */
  noCard?: boolean;
}

export function GraphWorkbench({
  nodes, links, description, height = 520, charge, highlighted, spotlight, actions, groupLabel,
  onSelect, onOpen, prefix = "g", initialView = "organic", fileName = "graph", noCard = false,
}: GraphWorkbenchProps) {
  const w = useWorkbench(nodes, links, { prefix, initialView });
  const { message } = App.useApp();
  const phone = !Grid.useBreakpoint().md;
  const [picked, setPicked] = useState<string | null>(null);
  const byKey = useMemo(() => new Map(nodes.map((node) => [node.key, node])), [nodes]);
  useEscapeToClose(w.full && !w.menu, () => w.setFull(false));

  // The graph redraws when its handlers change; these stay the same function
  // and call whatever the page passed last.
  const latest = useRef({ onSelect, onOpen, actions });
  latest.current = { onSelect, onOpen, actions };
  const select = useCallback((key: string | null) => {
    setPicked(key);
    latest.current.onSelect?.(key);
  }, []);
  const open = useCallback((key: string) => {
    const { onOpen: given, actions: offered } = latest.current;
    if (given) given(key);
    else offered?.(key)[0]?.onClick();
  }, []);
  const setMenu = w.setMenu;
  const menu = useCallback((key: string | null, point: { x: number; y: number }) => setMenu({ key, point }), [setMenu]);

  const pick = (key: string) => {
    select(key);
    w.graph.current?.focus(key);
  };
  const exportImage = () => {
    w.graph.current
      ?.toImage()
      .then((url) => {
        const link = document.createElement("a");
        link.href = url;
        link.download = `${fileName}.png`;
        link.click();
      })
      .catch(() => message.error("The picture could not be saved"));
  };

  // A node that was hidden, or is no longer in the data, is no longer picked.
  useEffect(() => {
    if (picked && !w.shown.some((node) => node.key === picked)) select(null);
  }, [picked, w.shown, select]);

  const node = picked ? byKey.get(picked) : undefined;
  return (
    <div className={`nu-gw${w.full ? " is-full" : ""}`} data-testid="graph-workbench">
      <Toolbar w={w} nodes={w.shown} phone={phone} onPick={pick} onExport={exportImage} />
      <div className="nu-gw-stage" style={w.full ? undefined : { height }}>
        <ForceGraph
          ref={w.graph}
          nodes={w.shown}
          links={w.shownLinks}
          fill
          charge={charge}
          highlighted={highlighted}
          spotlight={spotlight}
          selected={picked}
          view={w.view}
          order={w.order}
          settings={w.settings}
          onSelect={select}
          onOpen={open}
          onMenu={menu}
          description={description}
        />
        {node && !noCard && (
          <NodeCard w={w} node={node} byKey={byKey} actions={actions?.(node.key) ?? []} onPick={pick} onClose={() => select(null)} />
        )}
        <NodeMenu w={w} byKey={byKey} actions={actions} groupLabel={groupLabel} onExport={exportImage} />
      </div>
      <Legend w={w} nodes={nodes} groupLabel={groupLabel} />
      <p className="nu-gw-hint">
        Click a record to see it · double-click to open · right-click for more · drag to move{w.settings.pinOnDrag ? " and pin" : ""} · scroll to zoom
      </p>
    </div>
  );
}
