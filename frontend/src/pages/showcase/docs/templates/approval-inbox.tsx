import { Button, Card, Col, Descriptions, Input, List, Row, Segmented, Tag } from "antd";

import { PageHeader } from "@/components/PageHeader";
import { PersonAvatar } from "@/components/PersonAvatar";
import { EmptyState, Money, useUrlParam } from "@/framework";

const REQUESTS = [
  { id: "APR-00012", kind: "Discount", title: "18% discount on ORD-10422", who: "Otto Operator", initials: "OO", age: "2h", due: "in 20h", amount: 7_380, reason: "Three-year renewal; competitor offered 20%." },
  { id: "APR-00011", kind: "Expense", title: "Travel to Lyon", who: "Lars Holm", initials: "LH", age: "1d", due: "in 4h", amount: 412, reason: "Carrier meeting about the late deliveries." },
  { id: "APR-00009", kind: "Contract", title: "Halcyon renewal · new payment terms", who: "Mara Manager", initials: "MM", age: "3d", due: "overdue", amount: 1_200_000, reason: "Net 60 instead of net 30, in exchange for a longer term." },
];

function Detail({ request }: { request: (typeof REQUESTS)[number] }) {
  return (
    <Card title={request.title} extra={<Tag bordered={false}>{request.kind}</Tag>}>
      <Descriptions column={1} size="small" items={[
        { key: "who", label: "Asked by", children: <><PersonAvatar initials={request.initials} size="small" /> {request.who}, {request.age} ago</> },
        { key: "amount", label: "Amount", children: <Money value={request.amount} currency="EUR" /> },
        { key: "due", label: "Decide", children: request.due },
        { key: "why", label: "Why", children: request.reason },
      ]} />
      <Input.TextArea placeholder="A reason — required to reject" aria-label="Reason" autoSize={{ minRows: 2 }} />
      <div className="nx-ad-bar">
        <Button type="primary">Approve</Button>
        <Button danger>Reject</Button>
      </div>
    </Card>
  );
}

export default function ApprovalInboxTemplate() {
  // The open request is in the address: a link opens it, Back closes it.
  const [open, setOpen] = useUrlParam("request", { fallback: REQUESTS[0]!.id });
  const current = REQUESTS.find((request) => request.id === open);
  return (
    <div className="nx-ad">
      <PageHeader title="Approvals" subtitle="3 waiting on you · 1 overdue" actions={<Segmented aria-label="Which" options={["Waiting on me", "I asked", "Decided"]} />} />
      <Row gutter={[14, 14]}>
        <Col xs={24} lg={10}>
          <Card className="nx-ad-panel">
            <List dataSource={REQUESTS} renderItem={(request) => (
              <List.Item onClick={() => setOpen(request.id)} style={{ cursor: "pointer", background: request.id === open ? "var(--nu-accent-soft)" : undefined }} extra={<Tag color={request.due === "overdue" ? "red" : undefined} bordered={false}>{request.due}</Tag>}>
                <List.Item.Meta avatar={<PersonAvatar initials={request.initials} />} title={request.title} description={`${request.id} · ${request.kind} · ${request.who}`} />
              </List.Item>
            )} />
          </Card>
        </Col>
        <Col xs={24} lg={14}>{current ? <Detail request={current} /> : <EmptyState title="Pick a request" hint="Choose one from the queue to read it and decide." />}</Col>
      </Row>
    </div>
  );
}
