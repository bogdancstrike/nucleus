/**
 * What the reader has added to the community graph from its menu: a record's
 * neighbours pulled in from the data, and the shortest path between two
 * records, spotlit. Cleared when the graph is clustered around something else.
 */
import { App } from "antd";
import { useCallback, useEffect, useMemo, useState } from "react";

import { relationshipsApi, type NetworkEdge, type NetworkNode, type RecordNetwork } from "@/api/relationships";

const edgeKey = (edge: NetworkEdge) => `${edge.source}|${edge.target}|${edge.relation}`;

function merge(baseNodes: NetworkNode[], baseEdges: NetworkEdge[], nodes: NetworkNode[], edges: NetworkEdge[]) {
  const known = new Set(baseNodes.map((node) => node.key));
  const linked = new Set(baseEdges.map(edgeKey));
  return {
    nodes: [...baseNodes, ...nodes.filter((node) => !known.has(node.key) && known.add(node.key))],
    edges: [...baseEdges, ...edges.filter((edge) => !linked.has(edgeKey(edge)) && linked.add(edgeKey(edge)))],
  };
}

export function useGraphExtras(data: RecordNetwork | undefined, focus: string) {
  const { message } = App.useApp();
  const [added, setAdded] = useState<{ nodes: NetworkNode[]; edges: NetworkEdge[] }>({ nodes: [], edges: [] });
  const [pathFrom, setPathFrom] = useState<string | null>(null);
  const [path, setPath] = useState<string[] | null>(null);

  useEffect(() => {
    setAdded({ nodes: [], edges: [] });
    setPathFrom(null);
    setPath(null);
  }, [focus]);

  const merged = useMemo(() => merge(data?.nodes ?? [], data?.edges ?? [], added.nodes, added.edges), [data, added]);

  const add = useCallback((nodes: NetworkNode[], edges: NetworkEdge[]) => setAdded((was) => merge(was.nodes, was.edges, nodes, edges)), []);

  const expand = useCallback(
    async (key: string) => {
      try {
        const found = await relationshipsApi.expand(key);
        const before = new Set(merged.nodes.map((node) => node.key));
        const fresh = found.nodes.filter((node) => !before.has(node.key)).length;
        add(found.nodes, found.edges);
        void message.info(
          fresh === 0
            ? "All of its neighbours are already on the picture"
            : `${fresh} more ${fresh === 1 ? "record" : "records"} added${found.has_more ? ` (${found.total} in all)` : ""}`,
        );
      } catch {
        void message.error("Its neighbours could not be loaded");
      }
    },
    [add, merged.nodes, message],
  );

  const findPath = useCallback(
    async (to: string) => {
      if (!pathFrom) return;
      try {
        const found = await relationshipsApi.path(pathFrom, to);
        if (!found.found) {
          void message.warning("No chain of links joins these two within four steps");
          return;
        }
        add(found.nodes, found.edges);
        setPath(found.nodes.map((node) => node.key));
        setPathFrom(null);
        void message.success(`Joined in ${found.depth} ${found.depth === 1 ? "step" : "steps"}`);
      } catch {
        void message.error("The path could not be found");
      }
    },
    [add, message, pathFrom],
  );

  return { nodes: merged.nodes, edges: merged.edges, expand, pathFrom, setPathFrom, findPath, path, clearPath: () => setPath(null) };
}

export type GraphExtras = ReturnType<typeof useGraphExtras>;
