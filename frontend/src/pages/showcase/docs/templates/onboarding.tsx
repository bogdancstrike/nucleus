import { Button, Card, Col, List, Progress, Row } from "antd";
import { CheckCircleFilled, ClockCircleOutlined } from "@ant-design/icons";
import { useState } from "react";

import { EmptyState, PageHeader } from "@/framework";

const STEPS = [
  { key: "profile", title: "Add your photo and title", why: "So colleagues know who is asking.", action: "Open profile" },
  { key: "invite", title: "Invite your team", why: "Nucleus is better with the people you work with.", action: "Invite people" },
  { key: "import", title: "Bring in your customers", why: "A CSV is enough — columns are matched for you.", action: "Import a file" },
  { key: "dashboard", title: "Make your first dashboard", why: "The numbers you check every morning, on one page.", action: "New dashboard" },
];

export default function OnboardingTemplate() {
  const [done, setDone] = useState<string[]>(["profile"]);
  const percent = Math.round((done.length / STEPS.length) * 100);
  return (
    <div className="nx-ad">
      <PageHeader title={<>Welcome, <em>Ada</em></>} subtitle="Four steps to a workspace that is yours — about ten minutes" />
      <Row gutter={[14, 14]}>
        <Col xs={24} lg={15}>
          <Card title="Getting started" extra={<span>{done.length} of {STEPS.length} done</span>}>
            <Progress percent={percent} aria-label={`Getting started: ${percent}% done`} />
            <List dataSource={STEPS} renderItem={(step) => {
              const finished = done.includes(step.key);
              return (
                <List.Item actions={[finished ? <span key="ok">Done</span> : <Button key="go" type="primary" onClick={() => setDone((before) => [...before, step.key])}>{step.action}</Button>]}>
                  <List.Item.Meta avatar={finished ? <CheckCircleFilled style={{ color: "var(--nu-success)" }} /> : <ClockCircleOutlined />} title={step.title} description={step.why} />
                </List.Item>
              );
            }} />
          </Card>
        </Col>
        <Col xs={24} lg={9}>
          <Card title="Your dashboards">
            <EmptyState title="No dashboards yet" hint="Start from a template or an empty page; you can share it later." action={<Button type="primary">New dashboard</Button>} />
          </Card>
        </Col>
      </Row>
    </div>
  );
}
