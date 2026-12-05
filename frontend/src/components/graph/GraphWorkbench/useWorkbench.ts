/**
 * The workbench's state: where the reader is looking (view and order, kept in
 * the address so Back and a pasted link return to them), how they like it
 * drawn (settings, kept for next time), and what they have set aside for now
 * (hidden nodes and groups, a neighbourhood shown on its own, the open menu).
 */
import { useCallback, useMemo, useRef, useState } from "react";

import { DEFAULT_SETTINGS, type GraphController, type GraphLink, type GraphNode, type GraphOrder, type GraphSettings, type GraphView, type MenuPoint } from "@/components/graph/ForceGraph";
import { degrees, neighbours } from "@/components/graph/ForceGraph/layouts";
import { useSticky } from "@/hooks/useSticky";
import { useUrlState } from "@/hooks/useUrlState";
import type { Sticky } from "@/lib/sticky";

export const VIEWS: GraphView[] = ["organic", "clusters", "radial", "hierarchy", "circle"];
export const ORDERS: GraphOrder[] = ["group", "degree", "name"];

export interface MenuState {
  key: string | null;
  point: MenuPoint;
}

const pick = <T extends string>(value: string | null, allowed: T[], fallback: T): T =>
  allowed.includes(value as T) ? (value as T) : fallback;

export function useWorkbench(
  nodes: GraphNode[],
  links: GraphLink[],
  { prefix = "g", initialView = "organic" }: { prefix?: string; initialView?: GraphView } = {},
) {
  const { params, set } = useUrlState();
  const view = pick(params.get(`${prefix}view`), VIEWS, initialView);
  const order = pick(params.get(`${prefix}order`), ORDERS, "group");
  const setView = useCallback((next: GraphView) => set({ [`${prefix}view`]: next === initialView ? null : next }), [set, prefix, initialView]);
  const setOrder = useCallback((next: GraphOrder) => set({ [`${prefix}order`]: next === "group" ? null : next }), [set, prefix]);

  const [stored, setStored] = useSticky<Sticky>("graph.settings", DEFAULT_SETTINGS as unknown as Sticky);
  const settings = useMemo(() => ({ ...DEFAULT_SETTINGS, ...(stored as Partial<GraphSettings>) }), [stored]);
  const setSettings = useCallback(
    (patch: Partial<GraphSettings> | null) => setStored(patch ? ({ ...settings, ...patch }) : (DEFAULT_SETTINGS as unknown as Sticky)),
    [settings, setStored],
  );

  const [hidden, setHidden] = useState<Set<string>>(new Set());
  const [hiddenGroups, setHiddenGroups] = useState<Set<string>>(new Set());
  const [isolated, setIsolated] = useState<string | null>(null);
  const [menu, setMenu] = useState<MenuState | null>(null);
  const [full, setFull] = useState(false);
  const graph = useRef<GraphController>(null);

  const near = useMemo(() => neighbours(links), [links]);
  const degree = useMemo(() => degrees(nodes, links), [nodes, links]);

  // What is drawn: everything not set aside, or one node's neighbourhood.
  const shown = useMemo(() => {
    const keep = isolated ? new Set([isolated, ...(near.get(isolated) ?? [])]) : null;
    return nodes.filter((node) => !hidden.has(node.key) && !hiddenGroups.has(node.group ?? "") && (!keep || keep.has(node.key)));
  }, [nodes, hidden, hiddenGroups, isolated, near]);
  const shownLinks = useMemo(() => {
    const keys = new Set(shown.map((node) => node.key));
    return links.filter((link) => keys.has(link.source) && keys.has(link.target));
  }, [shown, links]);

  const hide = useCallback((key: string) => setHidden((was) => new Set(was).add(key)), []);
  const toggleGroup = useCallback(
    (group: string) =>
      setHiddenGroups((was) => {
        const next = new Set(was);
        if (next.has(group)) next.delete(group);
        else next.add(group);
        return next;
      }),
    [],
  );
  const showAll = useCallback(() => {
    setHidden(new Set());
    setHiddenGroups(new Set());
    setIsolated(null);
  }, []);
  /** Back to how the page first drew it: everything shown, nothing pinned, laid out afresh. */
  const reset = useCallback(() => {
    showAll();
    setMenu(null);
    graph.current?.relayout();
  }, [showAll]);

  return {
    view, setView, order, setOrder, settings, setSettings,
    hidden, hiddenGroups, hide, toggleGroup, isolated, setIsolated, showAll, reset,
    menu, setMenu, full, setFull, graph, near, degree, shown, shownLinks,
    setAside: hidden.size + hiddenGroups.size + (isolated ? 1 : 0),
  };
}

export type Workbench = ReturnType<typeof useWorkbench>;
