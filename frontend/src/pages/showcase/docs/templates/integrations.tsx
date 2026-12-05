import { Button, Card, Col, Drawer, Form, Input, Row, Switch, Tag } from "antd";
import { ApiOutlined, CloudOutlined, MailOutlined, MessageOutlined, SlackOutlined, WindowsOutlined } from "@ant-design/icons";
import { useState } from "react";

import { PageHeader } from "@/components/PageHeader";
import { useUrlOverlay } from "@/framework";

const APPS = [
  { key: "slack", name: "Slack", icon: <SlackOutlined />, what: "Post alerts and approvals into channels.", on: true },
  { key: "m365", name: "Microsoft 365", icon: <WindowsOutlined />, what: "Sign in with Microsoft; sync calendars.", on: true },
  { key: "smtp", name: "Email (SMTP)", icon: <MailOutlined />, what: "Send notifications from your own domain.", on: false },
  { key: "s3", name: "S3 storage", icon: <CloudOutlined />, what: "Keep files in your own bucket.", on: false },
  { key: "teams", name: "Teams", icon: <MessageOutlined />, what: "Approve requests from a Teams message.", on: false },
  { key: "webhooks", name: "Webhooks", icon: <ApiOutlined />, what: "Call your systems when records change.", on: true },
];

export default function IntegrationsTemplate() {
  const [on, setOn] = useState(() => Object.fromEntries(APPS.map((app) => [app.key, app.on])));
  // The open connection is in the address (`?connect=smtp`): Back closes the drawer.
  const connect = useUrlOverlay("connect");
  const opened = APPS.find((app) => app.key === connect.value);
  return (
    <div className="nx-ad">
      <PageHeader title="Integrations" subtitle={`${Object.values(on).filter(Boolean).length} of ${APPS.length} connected`} />
      <Row gutter={[14, 14]}>
        {APPS.map((app) => (
          <Col key={app.key} xs={24} sm={12} xl={8}>
            <Card
              title={<>{app.icon} {app.name}</>}
              extra={<Switch aria-label={`${app.name} on`} checked={on[app.key]} onChange={(value) => setOn((before) => ({ ...before, [app.key]: value }))} />}
              actions={[<Button key="set" type="text" onClick={() => connect.open(app.key)}>Configure</Button>]}
            >
              <p>{app.what}</p>
              {on[app.key] ? <Tag color="green" bordered={false}>Connected</Tag> : <Tag bordered={false}>Off</Tag>}
            </Card>
          </Col>
        ))}
      </Row>
      <Drawer title={opened ? `Configure ${opened.name}` : ""} open={!!opened} onClose={connect.close} extra={<Button type="primary" onClick={connect.close}>Save</Button>}>
        <Form layout="vertical">
          <Form.Item label="Endpoint or host" required><Input placeholder="https://hooks.example.com/…" /></Form.Item>
          <Form.Item label="Secret" extra="Stored encrypted; shown once."><Input.Password /></Form.Item>
        </Form>
      </Drawer>
    </div>
  );
}
