import { Button, Card, Checkbox, Input, Table, Tag } from "antd";
import { SearchOutlined } from "@ant-design/icons";
import { useState } from "react";

import { PageHeader } from "@/components/PageHeader";

const ROLES = ["Viewer", "Analyst", "Manager", "Administrator"];
const PERMISSIONS = [
  { group: "Records", code: "records.view", label: "See records" },
  { group: "Records", code: "records.export", label: "Export records" },
  { group: "Reports", code: "reports.view", label: "Run reports" },
  { group: "Reports", code: "reports.manage", label: "Build and schedule reports" },
  { group: "Administration", code: "users.view", label: "See people" },
  { group: "Administration", code: "roles.manage", label: "Change roles and permissions" },
];
const START: Record<string, string[]> = {
  Viewer: ["records.view"],
  Analyst: ["records.view", "records.export", "reports.view"],
  Manager: ["records.view", "records.export", "reports.view", "reports.manage", "users.view"],
  Administrator: PERMISSIONS.map((p) => p.code),
};

export default function RolesMatrixTemplate() {
  const [granted, setGranted] = useState(START);
  const [term, setTerm] = useState("");
  const changed = ROLES.some((role) => granted[role]!.join() !== START[role]!.join());
  const toggle = (role: string, code: string, on: boolean) =>
    setGranted((before) => ({ ...before, [role]: on ? [...before[role]!, code] : before[role]!.filter((c) => c !== code) }));
  const rows = PERMISSIONS.filter((p) => !term || p.label.toLowerCase().includes(term.toLowerCase()) || p.code.includes(term.toLowerCase()));
  return (
    <div className="nx-ad">
      <PageHeader
        title={<>Roles &amp; <em>permissions</em></>}
        subtitle="Tick to grant; nothing changes until you save"
        actions={<><Button disabled={!changed} onClick={() => setGranted(START)}>Discard</Button><Button type="primary" disabled={!changed}>Save changes</Button></>}
      />
      <div className="nx-ad-bar" role="search">
        <Input className="nx-ad-grow" prefix={<SearchOutlined />} value={term} onChange={(event) => setTerm(event.target.value)} placeholder="Find a permission" aria-label="Find a permission" />
      </div>
      <Card className="nx-ad-panel">
        <Table rowKey="code" size="small" pagination={false} dataSource={rows} scroll={{ x: 720 }} columns={[
          { title: "Permission", dataIndex: "label", fixed: "left", render: (label: string, row) => <>{label} <Tag bordered={false}>{row.group}</Tag><div className="nx-doc-muted">{row.code}</div></> },
          ...ROLES.map((role) => ({
            title: role, key: role, align: "center" as const,
            render: (_: unknown, row: (typeof PERMISSIONS)[number]) => (
              <Checkbox aria-label={`${role}: ${row.label}`} checked={granted[role]!.includes(row.code)} onChange={(event) => toggle(role, row.code, event.target.checked)} />
            ),
          })),
        ]} />
      </Card>
    </div>
  );
}
