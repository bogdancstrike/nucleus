import { Button, Card, Modal } from "antd";
import { CloseOutlined, EditOutlined, PlusOutlined } from "@ant-design/icons";
import { useState } from "react";

import type { DashboardWidget } from "@/api/dashboards";
import { ChartCard } from "@/components/ChartCard";
import { WidgetGrid } from "@/components/dashboards/WidgetGrid";
import { PageHeader } from "@/components/PageHeader";
import { StatCard } from "@/components/StatCard";

const widget = (id: string, kind: DashboardWidget["kind"], title: string, x: number, y: number, width: number, height: number): DashboardWidget =>
  ({ id, kind, title, subtitle: null, x, y, width, height, position: 0, config: {} });

const START = [
  widget("open", "KPI", "Open tickets", 0, 0, 4, 2),
  widget("breach", "KPI", "SLA breaches", 4, 0, 4, 2),
  widget("csat", "KPI", "Satisfaction", 8, 0, 4, 2),
  widget("hour", "BAR_CHART", "Tickets by hour", 0, 2, 8, 4),
  widget("mix", "PIE_CHART", "By channel", 8, 2, 4, 4),
];
const CATALOGUE = [{ kind: "KPI", label: "A number" }, { kind: "BAR_CHART", label: "A chart" }, { kind: "LIST", label: "A list of records" }, { kind: "MAP", label: "A map" }];

function Body({ item }: { item: DashboardWidget }) {
  if (item.id === "open") return <StatCard label="Open tickets" value={128} trend="down" polarity="down_is_good" changePercent={4} previous={133} />;
  if (item.id === "breach") return <StatCard label="SLA breaches" value={3} trend="up" polarity="down_is_good" changePercent={50} previous={2} />;
  if (item.id === "csat") return <StatCard label="Satisfaction" value={94} displayValue="94%" trend="up" polarity="up_is_good" changePercent={2} previous={92} />;
  if (item.id === "mix") return <ChartCard id="tmpl-my-mix" height={180} panel={{ kind: "pie", title: "By channel", series: [{ name: "Email", value: 61 }, { name: "Chat", value: 44 }, { name: "Phone", value: 23 }] }} />;
  return <ChartCard id={`tmpl-my-${item.id}`} height={180} panel={{ kind: "bar", title: item.title, series: ["8", "10", "12", "14", "16"].map((h, i) => ({ name: `${h}:00`, value: [12, 31, 22, 28, 19][i]! })) }} />;
}

export default function MyDashboardTemplate() {
  const [widgets, setWidgets] = useState(START);
  const [editing, setEditing] = useState(false);
  const [adding, setAdding] = useState(false);
  const add = (kind: string) => {
    setWidgets((before) => [...before, widget(`w${before.length}`, kind as DashboardWidget["kind"], "New widget", 0, 99, 4, 3)]);
    setAdding(false);
  };
  return (
    <div className="nx-ad">
      <PageHeader
        title={<>Support <em>today</em></>}
        subtitle={editing ? "Drag a widget to move it, its corner to resize it" : "My dashboard · shared with Support"}
        actions={<><Button icon={<PlusOutlined />} onClick={() => setAdding(true)}>Add widget</Button><Button type={editing ? "primary" : "default"} icon={<EditOutlined />} onClick={() => setEditing(!editing)}>{editing ? "Done" : "Customize"}</Button></>}
      />
      <WidgetGrid widgets={widgets} columns={12} editable={editing} onCommit={(placed) => setWidgets((before) => before.map((w) => ({ ...w, ...placed.find((p) => p.id === w.id) })))}>
        {(item) => (
          <Card size="small" title={editing ? item.title : undefined} extra={editing && <Button type="text" icon={<CloseOutlined />} aria-label={`Remove ${item.title}`} onClick={() => setWidgets((before) => before.filter((w) => w.id !== item.id))} />}>
            <Body item={item} />
          </Card>
        )}
      </WidgetGrid>
      <Modal title="Add a widget" open={adding} footer={null} onCancel={() => setAdding(false)}>
        {CATALOGUE.map((entry) => <Button key={entry.kind} block onClick={() => add(entry.kind)}>{entry.label}</Button>)}
      </Modal>
    </div>
  );
}
