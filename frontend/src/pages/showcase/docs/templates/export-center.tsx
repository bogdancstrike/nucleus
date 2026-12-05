import { Button, Card, Checkbox, Col, Form, Progress, Row, Segmented, Select, Table } from "antd";
import { DownloadOutlined } from "@ant-design/icons";

import { PageHeader } from "@/components/PageHeader";
import { StatusTag } from "@/components/StatusTag";
import { DateValue } from "@/framework";

const COLUMNS = ["Account", "Owner", "Segment", "Status", "Revenue", "Renewal date", "Country"];
const JOBS = [
  { id: "1", name: "customers-at-risk.xlsx", rows: 37, status: "RUNNING", progress: 64, at: "2026-12-05T09:40:00Z" },
  { id: "2", name: "orders-q4.csv", rows: 12_480, status: "COMPLETED", progress: 100, at: "2026-12-04T16:02:00Z" },
  { id: "3", name: "tickets-all.csv", rows: 0, status: "FAILED", progress: 100, at: "2026-12-03T11:15:00Z" },
];

function NewExport() {
  return (
    <Card title="New export">
      <Form layout="vertical" initialValues={{ dataset: "customers", columns: COLUMNS.slice(0, 5), format: "xlsx" }}>
        <Form.Item label="Rows" name="dataset">
          <Select options={[{ value: "customers", label: "Customers · saved search “At risk” (37)" }, { value: "orders", label: "Orders · this quarter (12,480)" }]} />
        </Form.Item>
        <Form.Item label="Columns" name="columns">
          <Checkbox.Group options={COLUMNS} />
        </Form.Item>
        <Form.Item label="Format" name="format">
          <Segmented aria-label="Format" options={[{ value: "csv", label: "CSV" }, { value: "xlsx", label: "Excel" }, { value: "json", label: "JSON" }]} />
        </Form.Item>
        <Button type="primary" icon={<DownloadOutlined />}>Start export</Button>
      </Form>
    </Card>
  );
}

export default function ExportCenterTemplate() {
  return (
    <div className="nx-ad">
      <PageHeader title="Exports" subtitle="Large exports run in the background — you are told when the file is ready" />
      <Row gutter={[14, 14]}>
        <Col xs={24} lg={10}><NewExport /></Col>
        <Col xs={24} lg={14}>
          <Card title="Recent exports">
            <Table rowKey="id" size="small" pagination={false} dataSource={JOBS} columns={[
              { title: "File", dataIndex: "name" },
              { title: "Rows", dataIndex: "rows", align: "right", render: (value: number) => value.toLocaleString() },
              { title: "State", dataIndex: "status", render: (value: string, row) => (value === "RUNNING" ? <Progress percent={row.progress} aria-label={`${row.name}: ${row.progress}% done`} /> : <StatusTag status={value} />) },
              { title: "Started", dataIndex: "at", render: (value: string) => <DateValue value={value} mode="relative" /> },
              { title: "", key: "get", render: (_: unknown, row) => row.status === "COMPLETED" && <Button type="text" icon={<DownloadOutlined />}>Download</Button> },
            ]} />
          </Card>
        </Col>
      </Row>
    </div>
  );
}
