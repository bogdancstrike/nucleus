/** What a record in the community graph offers, on its card and in its right-click menu. */
import { BgColorsOutlined, BranchesOutlined, ExportOutlined, NodeIndexOutlined, PlusCircleOutlined } from "@ant-design/icons";
import { useCallback, useMemo } from "react";
import { useNavigate } from "react-router-dom";

import type { NetworkNode, RecordNetwork } from "@/api/relationships";
import type { GraphAction } from "@/components/graph/GraphWorkbench";

import type { GraphExtras } from "./useGraphExtras";

export function useNodeActions(
  data: RecordNetwork | undefined,
  byKey: Map<string, NetworkNode>,
  onExplore: (entity: string, id: string) => void,
  onHighlight: (community: string) => void,
  extras: Pick<GraphExtras, "expand" | "pathFrom" | "setPathFrom" | "findPath">,
) {
  const navigate = useNavigate();
  const communityName = useMemo(() => new Map((data?.communities ?? []).map((c) => [c.id, c.label])), [data]);
  const groupLabel = useCallback((group: string) => communityName.get(group) ?? group, [communityName]);
  const actions = useCallback(
    (key: string): GraphAction[] => {
      const node = byKey.get(key);
      if (!node) return [];
      return [
        ...(node.explorable
          ? [
              { key: "explore", label: "Explore its connections", icon: <NodeIndexOutlined />, onClick: () => onExplore(node.entity, node.id) },
              { key: "open", label: "Open in Data Explorer", icon: <ExportOutlined />, onClick: () => navigate(`/explore?resource=${node.entity}&f.id=${node.id}`) },
            ]
          : []),
        { key: "expand", label: "Bring in its neighbours", icon: <PlusCircleOutlined />, onClick: () => void extras.expand(key) },
        extras.pathFrom && extras.pathFrom !== key
          ? { key: "path-to", label: `Path from ${byKey.get(extras.pathFrom)?.label ?? "there"} to here`, icon: <BranchesOutlined />, onClick: () => void extras.findPath(key) }
          : { key: "path-from", label: "Find a path from here…", icon: <BranchesOutlined />, onClick: () => extras.setPathFrom(key) },
        ...(node.community
          ? [{ key: "cluster", label: `Highlight ${communityName.get(node.community) ?? "its cluster"}`, icon: <BgColorsOutlined />, onClick: () => onHighlight(node.community) }]
          : []),
      ];
    },
    [byKey, communityName, navigate, onExplore, onHighlight, extras],
  );
  return { actions, groupLabel };
}
