import { Button, Card } from "antd";

import type { DashboardWidget } from "@/api/dashboards";
import { ChartCard } from "@/components/ChartCard";
import { StatCard } from "@/components/StatCard";
import { WidgetGrid } from "@/components/dashboards/WidgetGrid";
import { PageHeader } from "@/components/PageHeader";

import { PreviewStage } from "./PreviewStage";

const widget = (id: string, kind: DashboardWidget["kind"], title: string, x: number, y: number, width: number, height: number): DashboardWidget => ({
  id, kind, title, subtitle: null, x, y, width, height, position: 0, config: {},
});

const START: DashboardWidget[] = [
  widget("open", "KPI", "Open tickets", 0, 0, 4, 2),
  widget("breach", "KPI", "SLA breaches", 4, 0, 4, 2),
  widget("csat", "KPI", "Satisfaction", 8, 0, 4, 2),
  widget("hour", "BAR_CHART", "Tickets by hour", 0, 2, 12, 4),
];

const BODY: Record<string, JSX.Element> = {
  open: <StatCard label="Open tickets" value={128} trend="down" polarity="down_is_good" changePercent={4} previous={133} />,
  breach: <StatCard label="SLA breaches" value={3} trend="up" polarity="down_is_good" changePercent={50} previous={2} />,
  csat: <StatCard label="Satisfaction" value={94} displayValue="94%" trend="up" polarity="up_is_good" changePercent={2} previous={92} />,
  hour: <ChartCard id="onboarding-widgets" height={150} panel={{ kind: "bar", title: "Tickets by hour", series: ["8", "10", "12", "14", "16", "18"].map((name, i) => ({ name: `${name}:00`, value: [12, 31, 22, 28, 19, 7][i]! })) }} />,
};

/** My dashboards: the real widget grid, each widget the real card it draws. */
export default function WidgetsPreview() {
  return (
    <PreviewStage>
      <PageHeader title={<>Support <em>today</em></>} subtitle="My dashboard · shared with Support" actions={<><Button>Add widget</Button><Button type="primary">Arrange</Button></>} />
      <WidgetGrid widgets={START} columns={12} editable={false} onCommit={() => undefined}>
        {(item) => <Card size="small" className="nx-ob-live-widget">{BODY[item.id]}</Card>}
      </WidgetGrid>
    </PreviewStage>
  );
}
