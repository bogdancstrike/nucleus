/** What a record in the community graph offers, on its card and in its right-click menu. */
import { BgColorsOutlined, ExportOutlined, NodeIndexOutlined } from "@ant-design/icons";
import { useCallback, useMemo } from "react";
import { useNavigate } from "react-router-dom";

import type { NetworkNode, RecordNetwork } from "@/api/relationships";
import type { GraphAction } from "@/components/graph/GraphWorkbench";

export function useNodeActions(
  data: RecordNetwork | undefined,
  byKey: Map<string, NetworkNode>,
  onExplore: (entity: string, id: string) => void,
  onHighlight: (community: string) => void,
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
        { key: "cluster", label: `Highlight ${communityName.get(node.community) ?? "its cluster"}`, icon: <BgColorsOutlined />, onClick: () => onHighlight(node.community) },
      ];
    },
    [byKey, communityName, navigate, onExplore, onHighlight],
  );
  return { actions, groupLabel };
}
