import { Button, Card, Table } from "antd";
import { DownloadOutlined, SaveOutlined } from "@ant-design/icons";
import { useState } from "react";

import type { ExplorerField } from "@/api/explorer";
import { ConditionBuilder } from "@/components/explorer/ConditionBuilder";
import { PageHeader } from "@/components/PageHeader";
import { StatusTag } from "@/components/StatusTag";
import type { QueryNode } from "@/components/explorer/queryTree";
import "@/styles/find.css";

const field = (name: string, label: string, kind: ExplorerField["kind"], operators: string[], choices: string[] = []): ExplorerField => ({
  name, label, kind, operators, choices, sortable: true, filterable: true, searchable: kind === "text", facet: kind === "enum",
});
const FIELDS: ExplorerField[] = [
  field("title", "Title", "text", ["eq", "contains", "starts"]),
  field("status", "Status", "enum", ["eq", "ne", "in", "not_in"], ["OPEN", "IN_PROGRESS", "RESOLVED"]),
  field("priority", "Priority", "enum", ["eq", "ne", "in", "not_in"], ["LOW", "NORMAL", "HIGH", "CRITICAL"]),
  field("age_days", "Age (days)", "number", ["eq", "gt", "lt", "between"]),
];

const rule = (id: string, name: string, operator: string, value: unknown[]): QueryNode => ({ id, type: "rule", properties: { field: name, operator, value } });

// Status is Open AND (Priority is High or Critical OR older than 7 days)
const START: QueryNode = {
  id: "root", type: "group", properties: { conjunction: "AND", not: false },
  children1: {
    a: rule("a", "status", "select_equals", ["OPEN"]),
    g: { id: "g", type: "group", properties: { conjunction: "OR", not: false }, children1: {
      b: rule("b", "priority", "select_any_in", [["HIGH", "CRITICAL"]]),
      c: rule("c", "age_days", "greater", [7]),
    } },
  },
};

const ROWS = [
  { id: "1", title: "Printer on fire in the north wing", priority: "CRITICAL", age: 1 },
  { id: "2", title: "Export finishes but the file is empty", priority: "HIGH", age: 3 },
  { id: "3", title: "VPN drops every twenty minutes", priority: "NORMAL", age: 9 },
];

export default function AdvancedSearchTemplate() {
  const [tree, setTree] = useState(START);
  return (
    <div className="nx-ad">
      <PageHeader
        title={<>Advanced <em>search</em></>}
        subtitle="Tickets · 38 match these rules"
        actions={<><Button icon={<DownloadOutlined />}>Export</Button><Button type="primary" icon={<SaveOutlined />}>Save search</Button></>}
      />
      <ConditionBuilder fields={FIELDS} value={tree} onChange={setTree} />
      <Card className="nx-ad-panel">
        <Table rowKey="id" size="small" dataSource={ROWS} pagination={{ total: 38, pageSize: 25 }} columns={[
          { title: "Title", dataIndex: "title" },
          { title: "Priority", dataIndex: "priority", render: (value: string) => <StatusTag status={value} /> },
          { title: "Age (days)", dataIndex: "age", align: "right" },
        ]} />
      </Card>
    </div>
  );
}
