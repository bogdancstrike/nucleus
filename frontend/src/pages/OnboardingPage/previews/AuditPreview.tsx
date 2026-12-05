import { Card, Collapse } from "antd";

import { PageHeader } from "@/components/PageHeader";
import { AuditDiff } from "@/components/audit/AuditDiff";

import { PreviewStage } from "./PreviewStage";

const ENTRIES = [
  { key: "1", label: "Ada Administrator changed the role of Lars Holm · today 10:42", changes: [{ field: "role", from: "VIEWER", to: "ANALYST", kind: "changed" as const }, { field: "groups", from: null, to: "Finance", kind: "added" as const }] },
  { key: "2", label: "Mara Manager updated TIC-00041 · today 09:15", changes: [{ field: "priority", from: "NORMAL", to: "HIGH", kind: "changed" as const }, { field: "assignee", from: "Otto Operator", to: null, kind: "cleared" as const }] },
  { key: "3", label: "Otto Operator signed in from a new device · yesterday 18:03", changes: [] },
];

/** The audit log: who changed what, each entry opening to the real diff. */
export default function AuditPreview() {
  return (
    <PreviewStage>
      <PageHeader title={<>Audit <em>log</em></>} subtitle="Every change, with who made it and from where" />
      <Card size="small" className="nu-block">
        <Collapse defaultActiveKey={["1", "2"]} items={ENTRIES.map((entry) => ({ key: entry.key, label: entry.label, children: <AuditDiff changes={entry.changes} /> }))} />
      </Card>
    </PreviewStage>
  );
}
