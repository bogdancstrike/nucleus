import { Breadcrumb, Button, Card, Col, Row, Segmented, Table, Tree, Upload } from "antd";
import { FileExcelOutlined, FileImageOutlined, FilePdfOutlined, FolderOutlined, UploadOutlined } from "@ant-design/icons";

import { PageHeader } from "@/components/PageHeader";
import { DateValue, useUrlParam } from "@/framework";

const ICON = { pdf: <FilePdfOutlined />, xlsx: <FileExcelOutlined />, jpg: <FileImageOutlined /> };
const FILES = [
  { id: "1", name: "Q4 board pack.pdf", type: "pdf" as const, size: "2.4 MB", owner: "Mara Manager", at: "2026-12-04T10:00:00Z" },
  { id: "2", name: "Pipeline export.xlsx", type: "xlsx" as const, size: "310 KB", owner: "Otto Operator", at: "2026-12-02T15:30:00Z" },
  { id: "3", name: "Lyon hub.jpg", type: "jpg" as const, size: "1.1 MB", owner: "Lars Holm", at: "2026-11-29T08:12:00Z" },
  { id: "4", name: "Northwind framework agreement.pdf", type: "pdf" as const, size: "860 KB", owner: "Ada Administrator", at: "2026-10-26T09:00:00Z" },
];
const FOLDERS = [
  { key: "sales", title: "Sales", icon: <FolderOutlined />, children: [{ key: "sales/contracts", title: "Contracts", icon: <FolderOutlined /> }, { key: "sales/decks", title: "Decks", icon: <FolderOutlined /> }] },
  { key: "ops", title: "Operations", icon: <FolderOutlined /> },
  { key: "hr", title: "People", icon: <FolderOutlined /> },
];

function Grid() {
  return (
    <Row gutter={[12, 12]}>
      {FILES.map((file) => (
        <Col key={file.id} xs={12} md={8} xl={6}>
          <Card size="small" hoverable cover={<div style={{ fontSize: 36, textAlign: "center", padding: 18 }} aria-hidden="true">{ICON[file.type]}</div>}>
            <Card.Meta title={file.name} description={`${file.size} · ${file.owner}`} />
          </Card>
        </Col>
      ))}
    </Row>
  );
}

export default function FileManagerTemplate() {
  const [view, setView] = useUrlParam("view", { fallback: "list", allowed: ["list", "grid"] });
  return (
    <div className="nx-ad">
      <PageHeader
        title="Files"
        subtitle={<Breadcrumb items={[{ title: "All files" }, { title: "Sales" }]} />}
        actions={<><Segmented aria-label="View" value={view} onChange={(value) => setView(value as typeof view)} options={[{ value: "list", label: "List" }, { value: "grid", label: "Grid" }]} /><Upload showUploadList={false}><Button type="primary" icon={<UploadOutlined />}>Upload</Button></Upload></>}
      />
      <Row gutter={[14, 14]}>
        <Col xs={24} md={7} xl={5}>
          <Card size="small"><Tree showIcon defaultExpandAll selectedKeys={["sales"]} treeData={FOLDERS} /></Card>
        </Col>
        <Col xs={24} md={17} xl={19}>
          {view === "grid" ? <Grid /> : (
            <Card className="nx-ad-panel">
              <Table rowKey="id" size="small" pagination={false} rowSelection={{}} dataSource={FILES} columns={[
                { title: "Name", dataIndex: "name", render: (name: string, row) => <>{ICON[row.type]} {name}</> },
                { title: "Size", dataIndex: "size", align: "right" },
                { title: "Owner", dataIndex: "owner", responsive: ["md"] },
                { title: "Changed", dataIndex: "at", render: (value: string) => <DateValue value={value} mode="relative" /> },
              ]} />
            </Card>
          )}
        </Col>
      </Row>
    </div>
  );
}
