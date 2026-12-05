import { Button, Card, Col, Dropdown, Row, Segmented, Tag } from "antd";
import { HomeFilled, MoreOutlined, PlusOutlined, TeamOutlined } from "@ant-design/icons";

import { PageHeader } from "@/components/PageHeader";
import { PersonAvatar } from "@/components/PersonAvatar";
import { useUrlParam } from "@/framework";

const BOARDS = [
  { id: "1", name: "Support today", owner: "Ada Administrator", initials: "AA", widgets: 6, shared: "Support", home: true, mine: true },
  { id: "2", name: "Sales this quarter", owner: "Mara Manager", initials: "MM", widgets: 9, shared: "Sales", home: false, mine: false },
  { id: "3", name: "Warehouse KPIs", owner: "Otto Operator", initials: "OO", widgets: 4, shared: null, home: false, mine: false },
  { id: "4", name: "My renewals", owner: "Ada Administrator", initials: "AA", widgets: 3, shared: null, home: false, mine: true },
];

function BoardCard({ board }: { board: (typeof BOARDS)[number] }) {
  return (
    <Card
      hoverable
      title={<>{board.home && <HomeFilled aria-label="Home dashboard" />} {board.name}</>}
      extra={<Dropdown menu={{ items: [{ key: "home", label: "Make it my home" }, { key: "copy", label: "Duplicate" }, { key: "share", label: "Share…" }] }}><Button type="text" icon={<MoreOutlined />} aria-label={`More for ${board.name}`} /></Dropdown>}
    >
      {/* A miniature of the layout: one block per widget. */}
      <div className="nx-doc-grid" aria-hidden="true">
        {Array.from({ length: Math.min(board.widgets, 6) }, (_, i) => <Card key={i} size="small" />)}
      </div>
      <span className="nx-ad-who"><PersonAvatar initials={board.initials} size="small" /> {board.owner} · {board.widgets} widgets</span>
      {board.shared && <Tag bordered={false} icon={<TeamOutlined />}>{board.shared}</Tag>}
    </Card>
  );
}

export default function DashboardsGalleryTemplate() {
  const [whose, setWhose] = useUrlParam("whose", { fallback: "all", allowed: ["all", "mine", "shared"] });
  const shown = BOARDS.filter((board) => whose === "all" || (whose === "mine" ? board.mine : !board.mine));
  return (
    <div className="nx-ad">
      <PageHeader
        title="Dashboards"
        subtitle="Yours, and the ones shared with you"
        actions={<><Segmented aria-label="Whose" value={whose} onChange={(value) => setWhose(value as typeof whose)} options={[{ value: "all", label: "All" }, { value: "mine", label: "Mine" }, { value: "shared", label: "Shared" }]} /><Button type="primary" icon={<PlusOutlined />}>New dashboard</Button></>}
      />
      <Row gutter={[14, 14]}>
        {shown.map((board) => <Col key={board.id} xs={24} md={12} xl={8}><BoardCard board={board} /></Col>)}
      </Row>
    </div>
  );
}
