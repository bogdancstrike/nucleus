import { Button, Card, DatePicker, Input, Select, Table } from "antd";
import { DownloadOutlined, SearchOutlined } from "@ant-design/icons";

import { AuditDiff } from "@/components/audit/AuditDiff";
import { PageHeader } from "@/components/PageHeader";
import { PersonAvatar } from "@/components/PersonAvatar";
import { StatusTag } from "@/components/StatusTag";

const ENTRIES = [
  { id: "1", when: "Today 10:42", actor: "Ada Administrator", initials: "AA", action: "UPDATE", subject: "User · Lars Holm", ip: "10.0.4.12",
    changes: [{ field: "role", from: "VIEWER", to: "ANALYST", kind: "changed" as const }, { field: "groups", from: null, to: "Finance", kind: "added" as const }] },
  { id: "2", when: "Today 09:15", actor: "Mara Manager", initials: "MM", action: "UPDATE", subject: "Ticket · TIC-00041", ip: "10.0.4.31",
    changes: [{ field: "priority", from: "NORMAL", to: "HIGH", kind: "changed" as const }, { field: "assignee", from: "Otto Operator", to: null, kind: "cleared" as const }] },
  { id: "3", when: "Yesterday 18:03", actor: "Otto Operator", initials: "OO", action: "LOGIN", subject: "Session · new device", ip: "84.12.9.201", changes: [] },
  { id: "4", when: "Yesterday 14:20", actor: "Ada Administrator", initials: "AA", action: "DELETE", subject: "Report · Old pipeline", ip: "10.0.4.12",
    changes: [{ field: "name", from: "Old pipeline", to: null, kind: "cleared" as const }] },
];

export default function AuditLogTemplate() {
  return (
    <div className="nx-ad">
      <PageHeader title={<>Audit <em>log</em></>} subtitle="Every change, with who made it and from where — kept for 400 days" actions={<Button icon={<DownloadOutlined />}>Export CSV</Button>} />
      <div className="nx-ad-bar" role="search">
        <Input className="nx-ad-grow" prefix={<SearchOutlined />} placeholder="Search subjects" aria-label="Search subjects" />
        <Select aria-label="Who" placeholder="Anyone" style={{ minWidth: 140 }} options={[{ value: "AA", label: "Ada Administrator" }]} />
        <Select aria-label="Action" placeholder="Any action" style={{ minWidth: 130 }} options={["CREATE", "UPDATE", "DELETE", "LOGIN"].map((value) => ({ value }))} />
        <DatePicker.RangePicker aria-label="When" />
      </div>
      <Card className="nx-ad-panel">
        <Table
          rowKey="id"
          size="small"
          dataSource={ENTRIES}
          pagination={{ total: 2_814, pageSize: 50, simple: true }}
          expandable={{ rowExpandable: (row) => row.changes.length > 0, expandedRowRender: (row) => <AuditDiff changes={row.changes} />, defaultExpandedRowKeys: ["1"] }}
          columns={[
            { title: "When", dataIndex: "when", width: 140 },
            { title: "Who", dataIndex: "actor", render: (name: string, row) => <span className="nx-ad-who"><PersonAvatar initials={row.initials} size="small" /> {name}</span> },
            { title: "Action", dataIndex: "action", render: (value: string) => <StatusTag status={value} /> },
            { title: "Subject", dataIndex: "subject" },
            { title: "From", dataIndex: "ip", responsive: ["md"] },
          ]}
        />
      </Card>
    </div>
  );
}
