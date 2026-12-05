/**
 * The right-click menu: on a node, what the page can do with that record and
 * what the picture can do with it; on the background, what the picture can
 * do as a whole. Opened by a right click, the menu key or Shift+F10; closed
 * by choosing, clicking elsewhere or Esc.
 */
import {
  AimOutlined,
  CameraOutlined,
  CompressOutlined,
  CopyOutlined,
  EyeInvisibleOutlined,
  EyeOutlined,
  NodeIndexOutlined,
  PushpinOutlined,
  UndoOutlined,
} from "@ant-design/icons";
import { App, Dropdown, type MenuProps } from "antd";

import type { GraphNode } from "@/components/graph/ForceGraph";
import { useEscapeToClose } from "@/hooks/useEscapeToClose";

import type { Workbench } from "./useWorkbench";

/** Something the page offers for one node: open it, follow it, explore it… */
export interface GraphAction {
  key: string;
  label: string;
  icon?: React.ReactNode;
  onClick: () => void;
}

type Items = NonNullable<MenuProps["items"]>;

function nodeItems(w: Workbench, node: GraphNode, actions: GraphAction[], groupLabel?: string): Items {
  const pinned = w.graph.current?.pinned().includes(node.key) ?? false;
  const own: Items = actions.map((action) => ({ key: `a:${action.key}`, label: action.label, icon: action.icon }));
  return [
    ...own,
    ...(own.length > 0 ? [{ type: "divider" as const }] : []),
    { key: "focus", label: "Centre on it", icon: <AimOutlined /> },
    w.isolated === node.key
      ? { key: "unisolate", label: "Show everything again", icon: <EyeOutlined /> }
      : { key: "isolate", label: `Show only its ${w.near.get(node.key)?.size ?? 0} neighbours`, icon: <NodeIndexOutlined /> },
    { key: "pin", label: pinned ? "Unpin" : "Pin here", icon: <PushpinOutlined /> },
    { type: "divider" as const },
    { key: "hide", label: "Hide it", icon: <EyeInvisibleOutlined /> },
    ...(node.group ? [{ key: "hide-group", label: `Hide every ${groupLabel ?? node.group}`, icon: <EyeInvisibleOutlined /> }] : []),
    { key: "copy", label: "Copy name", icon: <CopyOutlined /> },
  ];
}

function backgroundItems(w: Workbench): Items {
  return [
    { key: "fit", label: "Fit to screen", icon: <CompressOutlined /> },
    { key: "relayout", label: "Lay out again", icon: <UndoOutlined /> },
    { key: "unpin", label: "Unpin everything", icon: <PushpinOutlined />, disabled: (w.graph.current?.pinned().length ?? 0) === 0 },
    { key: "show", label: w.setAside ? "Show what was hidden" : "Nothing is hidden", icon: <EyeOutlined />, disabled: !w.setAside },
    { type: "divider" as const },
    { key: "export", label: "Save as a picture", icon: <CameraOutlined /> },
  ];
}

export function NodeMenu({
  w,
  byKey,
  actions,
  groupLabel,
  onExport,
}: {
  w: Workbench;
  byKey: Map<string, GraphNode>;
  actions?: (key: string) => GraphAction[];
  groupLabel?: (group: string) => string;
  onExport: () => void;
}) {
  const { message } = App.useApp();
  const close = () => w.setMenu(null);
  useEscapeToClose(Boolean(w.menu), close);
  if (!w.menu) return null;
  const node = w.menu.key ? byKey.get(w.menu.key) : undefined;
  const own = node ? actions?.(node.key) ?? [] : [];
  const items = node ? nodeItems(w, node, own, node.group ? groupLabel?.(node.group) : undefined) : backgroundItems(w);

  const choose: MenuProps["onClick"] = ({ key }) => {
    close();
    const g = w.graph.current;
    if (key.startsWith("a:")) return own.find((action) => `a:${action.key}` === key)?.onClick();
    if (!node) {
      if (key === "fit") g?.fit();
      else if (key === "relayout") g?.relayout();
      else if (key === "unpin") g?.unpinAll();
      else if (key === "show") w.showAll();
      else if (key === "export") onExport();
      return undefined;
    }
    if (key === "focus") g?.focus(node.key);
    else if (key === "isolate") w.setIsolated(node.key);
    else if (key === "unisolate") w.setIsolated(null);
    else if (key === "pin") g?.togglePin(node.key);
    else if (key === "hide") w.hide(node.key);
    else if (key === "hide-group" && node.group) w.toggleGroup(node.group);
    else if (key === "copy") void navigator.clipboard?.writeText(node.label).then(() => message.success("Copied"));
    return undefined;
  };

  return (
    <Dropdown open menu={{ items, onClick: choose }} trigger={["click"]} onOpenChange={(open) => !open && close()}>
      <span className="nu-gw-menu-anchor" style={{ left: w.menu.point.x, top: w.menu.point.y }} data-testid="graph-menu" aria-hidden />
    </Dropdown>
  );
}
