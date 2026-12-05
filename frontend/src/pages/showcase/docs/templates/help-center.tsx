import { Card, Col, Collapse, Input, Row } from "antd";
import { BarChartOutlined, LockOutlined, SearchOutlined, TeamOutlined, ThunderboltOutlined, UploadOutlined } from "@ant-design/icons";
import { useState } from "react";

import { PageHeader } from "@/components/PageHeader";

const TOPICS = [
  { icon: <UploadOutlined />, title: "Importing data", articles: 12 },
  { icon: <BarChartOutlined />, title: "Dashboards and reports", articles: 18 },
  { icon: <ThunderboltOutlined />, title: "Workflows", articles: 9 },
  { icon: <TeamOutlined />, title: "People and roles", articles: 7 },
  { icon: <LockOutlined />, title: "Security and sign-in", articles: 11 },
];
const QUESTIONS = [
  { q: "How do I share a dashboard with my team?", a: "Open the dashboard, choose Share, and pick a group. Members see it under Shared with me." },
  { q: "Why can’t I see the Export button?", a: "Exporting needs the records.export permission. Ask an administrator to add it to your role." },
  { q: "Can I undo an import?", a: "Yes, for seven days: open the import under Imports and choose Undo. Records changed since are kept." },
  { q: "How do I change what reaches me by email?", a: "Notifications → Preferences: choose per kind whether it arrives in the app, by email, or both." },
];

export default function HelpCenterTemplate() {
  const [term, setTerm] = useState("");
  const shown = QUESTIONS.filter((item) => !term || `${item.q} ${item.a}`.toLowerCase().includes(term.toLowerCase()));
  return (
    <div className="nx-ad">
      <PageHeader title={<>How can we <em>help?</em></>} subtitle="Search the answers, or browse by topic" />
      <Input size="large" prefix={<SearchOutlined />} value={term} onChange={(event) => setTerm(event.target.value)} placeholder="Try “export” or “share a dashboard”" aria-label="Search help" allowClear />
      <Row gutter={[14, 14]}>
        {TOPICS.map((topic) => (
          <Col key={topic.title} xs={12} md={8} xl={8}>
            <Card hoverable size="small"><Card.Meta avatar={topic.icon} title={topic.title} description={`${topic.articles} articles`} /></Card>
          </Col>
        ))}
      </Row>
      <Card title={term ? `${shown.length} answers for “${term}”` : "Common questions"}>
        <Collapse ghost items={shown.map((item) => ({ key: item.q, label: item.q, children: <p>{item.a}</p> }))} />
      </Card>
    </div>
  );
}
