import { Button, Card, Col, Descriptions, Input, Row, Segmented, Timeline } from "antd";
import { MailOutlined, MessageOutlined, PhoneOutlined, SwapOutlined } from "@ant-design/icons";

import { PageHeader } from "@/components/PageHeader";
import { PersonAvatar } from "@/components/PersonAvatar";
import { StatusTag } from "@/components/StatusTag";
import { Money } from "@/framework";

const EVENTS = [
  { icon: <MessageOutlined />, who: "Mara Manager", what: "commented", body: "They want the renewal signed before the price change in January.", when: "Today 10:12" },
  { icon: <SwapOutlined />, who: "Ada Administrator", what: "changed the status from Active to At risk", when: "Yesterday 16:40" },
  { icon: <PhoneOutlined />, who: "Mara Manager", what: "logged a 25-minute call with Lars Holm", body: "Budget confirmed; legal reviewing the payment terms.", when: "2 Dec" },
  { icon: <MailOutlined />, who: "Otto Operator", what: "sent the renewal quote", when: "28 Nov" },
];

export default function RecordTimelineTemplate() {
  return (
    <div className="nx-ad">
      <PageHeader title="Northwind DACH" subtitle="Customer · Enterprise · Berlin" tag={<StatusTag status="AT_RISK" />} onBack={() => window.history.back()} actions={<Button type="primary">Log a call</Button>} />
      <Row gutter={[14, 14]}>
        <Col xs={24} lg={8}>
          <Card title="Facts">
            <Descriptions column={1} size="small" items={[
              { key: "owner", label: "Owner", children: <><PersonAvatar initials="MM" size="small" /> Mara Manager</> },
              { key: "revenue", label: "Revenue", children: <Money value={402_100} currency="EUR" /> },
              { key: "renewal", label: "Renews", children: "31 Jan 2027" },
              { key: "contact", label: "Contact", children: "Lars Holm · lars@northwind.example" },
            ]} />
          </Card>
        </Col>
        <Col xs={24} lg={16}>
          <Card title="Timeline" extra={<Segmented aria-label="Show" options={["Everything", "Comments", "Changes"]} />}>
            <Input.TextArea placeholder="Write a comment — @ to mention someone" aria-label="Comment" autoSize={{ minRows: 2 }} />
            <Timeline items={EVENTS.map((event) => ({
              dot: event.icon,
              children: <><b>{event.who}</b> {event.what} <span className="nx-doc-muted">· {event.when}</span>{event.body && <p>{event.body}</p>}</>,
            }))} />
          </Card>
        </Col>
      </Row>
    </div>
  );
}
