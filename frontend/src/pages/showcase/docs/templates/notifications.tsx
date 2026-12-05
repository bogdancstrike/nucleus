import { Badge, Button, Card, List, Segmented, Tag } from "antd";
import { MessageOutlined, CheckOutlined, SafetyOutlined, UserAddOutlined } from "@ant-design/icons";
import { useState } from "react";

import { PageHeader } from "@/components/PageHeader";
import { useUrlParam } from "@/framework";

const START = [
  { id: "1", kind: "mention", icon: <MessageOutlined />, title: "Otto mentioned you on TIC-00041", body: "“@Ada can you check the printer vendor?”", when: "5m", read: false },
  { id: "2", kind: "approval", icon: <CheckOutlined />, title: "A discount of 18% waits for your approval", body: "ORD-10422 · Northwind DACH", when: "1h", read: false },
  { id: "3", kind: "security", icon: <SafetyOutlined />, title: "A new sign-in from Lisbon", body: "Chrome on macOS · not you? Sign out everywhere.", when: "1d", read: false },
  { id: "4", kind: "assignment", icon: <UserAddOutlined />, title: "You were assigned PLAT-00042", body: "Retire password sign-in", when: "1d", read: true },
];
const KINDS = ["all", "mention", "approval", "security", "assignment"];

export default function NotificationsTemplate() {
  const [items, setItems] = useState(START);
  const [kind, setKind] = useUrlParam("kind", { fallback: "all", allowed: KINDS });
  const shown = items.filter((item) => kind === "all" || item.kind === kind);
  const unread = items.filter((item) => !item.read).length;
  const markRead = (id?: string) => setItems((before) => before.map((item) => (!id || item.id === id ? { ...item, read: true } : item)));
  return (
    <div className="nx-ad">
      <PageHeader
        title="Notifications"
        subtitle={unread ? `${unread} unread` : "All caught up"}
        actions={<Button icon={<CheckOutlined />} disabled={!unread} onClick={() => markRead()}>Mark all read</Button>}
      />
      <Segmented aria-label="Kind" value={kind} onChange={(value) => setKind(value)} options={KINDS.map((value) => ({ value, label: value.charAt(0).toUpperCase() + value.slice(1) }))} />
      <Card className="nx-ad-panel">
        <List dataSource={shown} renderItem={(item) => (
          <List.Item
            actions={[!item.read && <Button key="read" type="text" onClick={() => markRead(item.id)}>Mark read</Button>]}
            extra={<span className="nx-doc-muted">{item.when}</span>}
          >
            <List.Item.Meta
              avatar={<Badge dot={!item.read}>{item.icon}</Badge>}
              title={<span style={{ fontWeight: item.read ? 400 : 600 }}>{item.title}</span>}
              description={<>{item.body} <Tag bordered={false}>{item.kind}</Tag></>}
            />
          </List.Item>
        )} />
      </Card>
    </div>
  );
}
