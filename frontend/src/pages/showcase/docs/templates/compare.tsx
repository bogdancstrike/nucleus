import { Card, Switch, Table, Tag } from "antd";
import { useState } from "react";

import { PageHeader } from "@/components/PageHeader";
import { StatusTag } from "@/components/StatusTag";

const ROWS = [
  { field: "Tier", a: "Enterprise", b: "Standard", c: "Enterprise" },
  { field: "Status", a: "ACTIVE", b: "AT_RISK", c: "ACTIVE" },
  { field: "Owner", a: "Mara Manager", b: "Otto Operator", c: "Mara Manager" },
  { field: "Region", a: "DACH", b: "Nordics", c: "Benelux" },
  { field: "Accounts", a: "11", b: "11", c: "4" },
  { field: "Revenue", a: "€402,100", b: "€88,400", c: "€1.2M" },
  { field: "Renewal", a: "31 Jan 2027", b: "30 Jun 2027", c: "31 Jan 2027" },
  { field: "Payment terms", a: "Net 30", b: "Net 30", c: "Net 60" },
];
const differs = (row: (typeof ROWS)[number]) => new Set([row.a, row.b, row.c]).size > 1;
const cell = (value: string, row: (typeof ROWS)[number]) => (row.field === "Status" ? <StatusTag status={value} /> : value);

export default function CompareTemplate() {
  const [onlyDiff, setOnlyDiff] = useState(false);
  const rows = onlyDiff ? ROWS.filter(differs) : ROWS;
  return (
    <div className="nx-ad">
      <PageHeader
        title={<>Compare <em>customers</em></>}
        subtitle={`Three accounts side by side — ${ROWS.filter(differs).length} of ${ROWS.length} fields differ`}
        actions={<label><Switch checked={onlyDiff} onChange={setOnlyDiff} aria-label="Only the differences" /> Only the differences</label>}
      />
      <Card className="nx-ad-panel">
        <Table rowKey="field" size="small" pagination={false} dataSource={rows} scroll={{ x: 640 }}
          rowClassName={(row) => (differs(row) ? "nx-doc-differs" : "")}
          columns={[
            { title: "Field", dataIndex: "field", fixed: "left", render: (field: string, row) => <>{field} {differs(row) && <Tag color="orange" bordered={false}>differs</Tag>}</> },
            { title: "Northwind DACH", dataIndex: "a", render: cell },
            { title: "Cobalt Partners", dataIndex: "b", render: cell },
            { title: "Halcyon Solutions", dataIndex: "c", render: cell },
          ]} />
      </Card>
    </div>
  );
}
