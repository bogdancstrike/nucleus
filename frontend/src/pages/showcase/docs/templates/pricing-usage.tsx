import { Button, Card, Col, Progress, Row, Table, Tag } from "antd";
import { CheckOutlined, DownloadOutlined } from "@ant-design/icons";

import { PageHeader } from "@/components/PageHeader";
import { DateValue, Money } from "@/framework";

const PLANS = [
  { name: "Team", price: 9, features: ["10 dashboards", "5 GB files", "Email support"] },
  { name: "Business", price: 24, features: ["Unlimited dashboards", "100 GB files", "Workflows and approvals", "The assistant"], current: true },
  { name: "Enterprise", price: null, features: ["Single sign-on", "Audit export", "A named contact"] },
];
const USAGE = [
  { label: "Seats", used: 42, of: 50, unit: "" },
  { label: "File storage", used: 71, of: 100, unit: " GB" },
  { label: "Assistant questions this month", used: 9_400, of: 10_000, unit: "" },
];
const INVOICES = [
  { id: "INV-2026-12", at: "2026-12-01", amount: 1_008, status: "Due" },
  { id: "INV-2026-11", at: "2026-11-01", amount: 1_008, status: "Paid" },
  { id: "INV-2026-10", at: "2026-10-01", amount: 960, status: "Paid" },
];

export default function PricingUsageTemplate() {
  return (
    <div className="nx-ad">
      <PageHeader title={<>Plan &amp; <em>usage</em></>} subtitle="Business · 42 seats · renews 1 January" />
      <Row gutter={[14, 14]}>
        {PLANS.map((plan) => (
          <Col key={plan.name} xs={24} md={8}>
            <Card title={plan.name} extra={plan.current && <Tag color="blue" bordered={false}>Your plan</Tag>}>
              <h3>{plan.price === null ? "Talk to us" : <><Money value={plan.price} currency="EUR" /> per seat / month</>}</h3>
              <ul style={{ listStyle: "none", padding: 0 }}>{plan.features.map((feature) => <li key={feature}><CheckOutlined /> {feature}</li>)}</ul>
              <Button block type={plan.current ? "default" : "primary"} disabled={plan.current}>{plan.current ? "Current plan" : plan.price === null ? "Contact sales" : "Switch"}</Button>
            </Card>
          </Col>
        ))}
      </Row>
      <Card title="This month">
        {USAGE.map((meter) => {
          const percent = Math.round((meter.used / meter.of) * 100);
          return (
            <div key={meter.label}>
              <span>{meter.label}: {meter.used.toLocaleString()}{meter.unit} of {meter.of.toLocaleString()}{meter.unit}</span>
              <Progress percent={percent} aria-label={`${meter.label}: ${percent}% used`} status={percent >= 90 ? "exception" : "normal"} />
            </div>
          );
        })}
      </Card>
      <Card title="Invoices" className="nx-ad-panel">
        <Table rowKey="id" size="small" pagination={false} dataSource={INVOICES} columns={[
          { title: "Invoice", dataIndex: "id" },
          { title: "Date", dataIndex: "at", render: (value: string) => <DateValue value={value} /> },
          { title: "Amount", dataIndex: "amount", align: "right", render: (value: number) => <Money value={value} currency="EUR" /> },
          { title: "", dataIndex: "status", render: (value: string) => <Tag color={value === "Due" ? "orange" : "green"} bordered={false}>{value}</Tag> },
          { title: "", key: "pdf", render: () => <Button type="text" icon={<DownloadOutlined />}>PDF</Button> },
        ]} />
      </Card>
    </div>
  );
}
