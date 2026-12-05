import { Button, Card, List } from "antd";
import { PlusOutlined } from "@ant-design/icons";

import { EmptyState } from "@/components/EmptyState";
import { PageHeader } from "@/components/PageHeader";

const STARTS = [
  { title: "Support today", what: "Open tickets, SLA breaches and the oldest five." },
  { title: "Sales this quarter", what: "Revenue, pipeline by stage and top accounts." },
  { title: "Operations", what: "Late deliveries, hubs on a map and stock levels." },
];

export default function EmptyPageTemplate() {
  return (
    <div className="nx-ad">
      <PageHeader title="My dashboards" subtitle="Nothing built yet" />
      <Card>
        <EmptyState
          title="No dashboards yet"
          hint="A dashboard is a set of questions you want answered every morning — open tickets, revenue this week, the five oldest orders."
          action={<Button type="primary" icon={<PlusOutlined />}>Build your first</Button>}
        />
      </Card>
      <Card title="Or start from one of these">
        <List
          grid={{ gutter: 12, xs: 1, md: 3 }}
          dataSource={STARTS}
          renderItem={(start) => (
            <List.Item>
              <Card size="small" hoverable><Card.Meta title={start.title} description={start.what} /></Card>
            </List.Item>
          )}
        />
      </Card>
    </div>
  );
}
