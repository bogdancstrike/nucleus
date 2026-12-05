import { Card, Col, Row, Segmented, Table } from "antd";

import { ChartCard } from "@/components/ChartCard";
import { PageHeader } from "@/components/PageHeader";
import { StatCard } from "@/components/StatCard";
import { useUrlParam } from "@/framework";

const MONTHS = ["Jul", "Aug", "Sep", "Oct", "Nov", "Dec"];
const COHORTS = [
  { month: "Jul", size: 212, m1: 71, m2: 58, m3: 52 },
  { month: "Aug", size: 248, m1: 74, m2: 61, m3: 55 },
  { month: "Sep", size: 231, m1: 69, m2: 57, m3: null },
  { month: "Oct", size: 266, m1: 77, m2: null, m3: null },
];
const pct = (value: number | null) => (value === null ? "—" : `${value}%`);

export default function AnalyticsTemplate() {
  // The period is in the address: share the link, get the same view.
  const [period, setPeriod] = useUrlParam("period", { fallback: "6m", allowed: ["30d", "6m", "12m"] });
  return (
    <div className="nx-ad">
      <PageHeader
        title={<>Orders <em>analytics</em></>}
        subtitle="Compared with the period before"
        actions={<Segmented aria-label="Period" value={period} onChange={(value) => setPeriod(value as typeof period)} options={[{ value: "30d", label: "30 days" }, { value: "6m", label: "6 months" }, { value: "12m", label: "12 months" }]} />}
      />
      <div className="nx-doc-grid">
        <StatCard label="Revenue" value={482300} unit="EUR" trend="up" polarity="up_is_good" changePercent={12} previous={429100} />
        <StatCard label="Orders" value={1240} trend="up" polarity="up_is_good" changePercent={6} previous={1170} />
        <StatCard label="Conversion" value={6.9} displayValue="6.9%" trend="down" polarity="up_is_good" changePercent={3} previous={7.1} />
      </div>
      <Row gutter={[14, 14]}>
        <Col xs={24} lg={14}>
          <ChartCard id="tmpl-analytics-trend" height={220} panel={{ kind: "area", title: "Revenue by month (k€)", series: MONTHS.map((name, i) => ({ name, value: [310, 352, 401, 429, 455, 482][i]! })) }} />
        </Col>
        <Col xs={24} lg={10}>
          <ChartCard id="tmpl-analytics-funnel" height={220} panel={{ kind: "bar", title: "From visit to order", series: [{ name: "Visits", value: 18000 }, { name: "Carts", value: 4100 }, { name: "Checkouts", value: 1700 }, { name: "Orders", value: 1240 }] }} />
        </Col>
        <Col xs={24} lg={10}>
          <ChartCard id="tmpl-analytics-mix" height={220} panel={{ kind: "pie", title: "Orders by channel", series: [{ name: "Web", value: 720 }, { name: "Phone", value: 310 }, { name: "Partner", value: 210 }] }} />
        </Col>
        <Col xs={24} lg={14}>
          <Card title="Customers still ordering, by first month">
            <Table rowKey="month" size="small" pagination={false} dataSource={COHORTS} columns={[
              { title: "First order", dataIndex: "month" },
              { title: "Customers", dataIndex: "size", align: "right" },
              { title: "Month 1", dataIndex: "m1", align: "right", render: pct },
              { title: "Month 2", dataIndex: "m2", align: "right", render: pct },
              { title: "Month 3", dataIndex: "m3", align: "right", render: pct },
            ]} />
          </Card>
        </Col>
      </Row>
    </div>
  );
}
