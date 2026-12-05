import { Card, Table } from "antd";

import type { RoleMatrix, RoleRow } from "@/api/roles";
import { PageHeader } from "@/components/PageHeader";
import { buildRows, type MatrixRow } from "@/pages/RolesPage/matrix";
import { matrixColumns } from "@/pages/RolesPage/matrixColumns";

import { PreviewStage } from "./PreviewStage";

const role = (code: string, name: string, permissions: string[], users: number): RoleRow => ({
  id: code, code, name, description: "", rank: 0, color: "", is_system: true, is_default: false, permissions, permission_labels: [],
  user_count: users, default_permissions: permissions, customised: false, is_yours: false,
});

const DATA: RoleMatrix = {
  items: [
    role("VIEWER", "Viewer", ["records.view"], 14),
    role("ANALYST", "Analyst", ["records.view", "records.export", "reports.view"], 6),
    role("MANAGER", "Manager", ["records.view", "records.export", "reports.view", "reports.manage", "users.view"], 4),
    role("ADMINISTRATOR", "Administrator", ["records.view", "records.export", "reports.view", "reports.manage", "users.view", "roles.manage"], 2),
  ],
  total: 4, your_role: "ADMINISTRATOR",
  permissions: { total: 6, groups: [
    { name: "Records", permissions: [{ code: "records.view", label: "See records" }, { code: "records.export", label: "Export records" }] },
    { name: "Reports", permissions: [{ code: "reports.view", label: "Run reports" }, { code: "reports.manage", label: "Build and schedule reports" }] },
    { name: "Administration", permissions: [{ code: "users.view", label: "See people" }, { code: "roles.manage", label: "Change roles and permissions" }] },
  ] },
};

/** Roles and permissions: the real matrix, roles against permissions. */
export default function RolesPreview() {
  const page = {
    data: DATA, phone: false, folded: new Set<string>(), toggleGroup: () => undefined, staged: {}, save: { isPending: false }, stage: () => undefined,
    isGranted: (r: RoleRow, code: string) => r.permissions.includes(code),
  } as unknown as Parameters<typeof matrixColumns>[0];
  return (
    <PreviewStage>
      <PageHeader title={<>Roles &amp; <em>permissions</em></>} subtitle="4 roles · 6 permissions shown" />
      <Card size="small" className="nu-block">
        <Table<MatrixRow> rowKey="key" size="small" pagination={false} columns={matrixColumns(page)} dataSource={buildRows(DATA, "")}
          rowClassName={(row) => (row.kind === "group" ? "nu-matrix-group" : "")} />
      </Card>
    </PreviewStage>
  );
}
