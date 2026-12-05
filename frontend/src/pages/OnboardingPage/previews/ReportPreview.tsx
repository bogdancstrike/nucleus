import { Card, Table, Tag } from "antd";
import { ClockCircleOutlined } from "@ant-design/icons";

import { ChartCard } from "@/components/ChartCard";
import { PageHeader } from "@/components/PageHeader";
import { Money } from "@/framework";

import { PreviewStage } from "./PreviewStage";

const ROWS = [
  { stage: "Qualified", deals: 42, value: 1_240_000 },
  { stage: "Proposal", deals: 18, value: 860_000 },
  { stage: "Negotiation", deals: 7, value: 410_000 },
  { stage: "Won", deals: 5, value: 290_000 },
];

/** A report: its chart and its table, as the report page lays them out, on a schedule. */
export default function ReportPreview() {
  return (
    <PreviewStage>
      <PageHeader title={<>Weekly <em>pipeline</em></>} subtitle="Report · Deals by stage" tag={<Tag bordered={false} icon={<ClockCircleOutlined />}>Mondays 08:00 · PDF to Sales leads</Tag>} />
      <ChartCard id="onboarding-report" height={200} panel={{ kind: "bar", title: "Pipeline value by stage", unit: "currency", series: ROWS.map((row) => ({ name: row.stage, value: row.value })) }} />
      <div className="nx-ob-stage-gap" />
      <Card size="small" className="nu-block">
        <Table size="small" pagination={false} rowKey="stage" dataSource={ROWS} columns={[
          { title: "Stage", dataIndex: "stage" },
          { title: "Deals", dataIndex: "deals", align: "right" },
          { title: "Value", dataIndex: "value", align: "right", render: (value: number) => <Money value={value} currency="EUR" /> },
        ]} />
      </Card>
    </PreviewStage>
  );
}
