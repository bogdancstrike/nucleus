/** The workbench's toolbar: view, order, find a node, the camera, reset, settings, picture and full screen. */
import {
  CameraOutlined,
  CompressOutlined,
  ExpandOutlined,
  FullscreenExitOutlined,
  FullscreenOutlined,
  MinusOutlined,
  PlusOutlined,
  SettingOutlined,
  UndoOutlined,
} from "@ant-design/icons";
import { Button, Popover, Segmented, Select, Space, Tooltip } from "antd";

import type { GraphNode, GraphOrder, GraphView } from "@/components/graph/ForceGraph";

import { SettingsPanel } from "./SettingsPanel";
import type { Workbench } from "./useWorkbench";
import { ORDERS, VIEWS } from "./useWorkbench";

export const VIEW_LABELS: Record<GraphView, { label: string; hint: string }> = {
  organic: { label: "Organic", hint: "Let the links pull related records together" },
  clusters: { label: "Clusters", hint: "One island per group" },
  radial: { label: "Radial", hint: "Rings by distance from the centre record" },
  hierarchy: { label: "Tree", hint: "Rows by distance from the centre record" },
  circle: { label: "Circle", hint: "Everything round one circle, in the chosen order" },
};

const ORDER_LABELS: Record<GraphOrder, string> = { group: "By group", degree: "Most connected first", name: "By name" };

function Tool({ title, icon, onClick, testId, active }: { title: string; icon: React.ReactNode; onClick?: () => void; testId: string; active?: boolean }) {
  return (
    <Tooltip title={title}>
      <Button type={active ? "primary" : "text"} icon={icon} aria-label={title} onClick={onClick} data-testid={testId} />
    </Tooltip>
  );
}

export function Toolbar({ w, nodes, phone, onPick, onExport }: { w: Workbench; nodes: GraphNode[]; phone: boolean; onPick: (key: string) => void; onExport: () => void }) {
  const views = VIEWS.map((value) => ({ value, label: <Tooltip title={VIEW_LABELS[value].hint}>{VIEW_LABELS[value].label}</Tooltip> }));
  return (
    <div className="nu-gw-bar" role="toolbar" aria-label="Graph tools">
      <Space wrap size={6} className="nu-gw-bar-left">
        {phone ? (
          <Select<GraphView> value={w.view} onChange={w.setView} aria-label="View" data-testid="graph-view" popupMatchSelectWidth={false}
            options={VIEWS.map((value) => ({ value, label: VIEW_LABELS[value].label }))} />
        ) : (
          <Segmented<GraphView> value={w.view} onChange={w.setView} options={views} aria-label="View" data-testid="graph-view" />
        )}
        <Select<GraphOrder>
          value={w.order}
          onChange={w.setOrder}
          aria-label="Order"
          data-testid="graph-order"
          disabled={w.view === "organic" || w.view === "clusters"}
          title={w.view === "organic" || w.view === "clusters" ? "Order applies to the radial, tree and circle views" : undefined}
          popupMatchSelectWidth={false}
          options={ORDERS.map((value) => ({ value, label: ORDER_LABELS[value] }))}
        />
        <Select
          showSearch
          allowClear
          value={null}
          placeholder="Find in graph…"
          aria-label="Find in graph"
          data-testid="graph-search"
          className="nu-gw-search"
          optionFilterProp="label"
          onSelect={(key: string | null) => key && onPick(key)}
          options={nodes.map((node) => ({ value: node.key, label: node.label }))}
          popupMatchSelectWidth={false}
        />
      </Space>
      <Space size={2} className="nu-gw-bar-right">
        <Tool title="Zoom in" icon={<PlusOutlined />} onClick={() => w.graph.current?.zoomBy(1.4)} testId="graph-zoom-in" />
        <Tool title="Zoom out" icon={<MinusOutlined />} onClick={() => w.graph.current?.zoomBy(1 / 1.4)} testId="graph-zoom-out" />
        <Tool title="Fit to screen" icon={<CompressOutlined />} onClick={() => w.graph.current?.fit()} testId="graph-fit" />
        <Tool title="Reset — show everything, unpin and lay out again" icon={<UndoOutlined />} onClick={w.reset} testId="graph-reset" />
        <Popover trigger="click" placement="bottomRight" content={<SettingsPanel w={w} />} title="Graph settings">
          <Button type="text" icon={<SettingOutlined />} aria-label="Graph settings" data-testid="graph-settings" />
        </Popover>
        <Tool title="Save as a picture" icon={<CameraOutlined />} onClick={onExport} testId="graph-export" />
        <Tool
          title={w.full ? "Leave full screen" : "Full screen"}
          icon={w.full ? <FullscreenExitOutlined /> : phone ? <ExpandOutlined /> : <FullscreenOutlined />}
          onClick={() => w.setFull(!w.full)}
          testId="graph-full"
        />
      </Space>
    </div>
  );
}
