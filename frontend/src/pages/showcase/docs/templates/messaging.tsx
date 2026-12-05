import { Button, Card, Input } from "antd";
import { SendOutlined } from "@ant-design/icons";
import { useState } from "react";

import type { ChannelSummary } from "@/api/chat";
import type { RecordComment } from "@/api/comments";
import { ChannelRail } from "@/components/collab/ChannelRail";
import { MessageItem } from "@/components/collab/MessageItem";
import { useUrlParam } from "@/framework";
import "@/styles/collab.css";

const ago = (minutes: number) => new Date(Date.now() - minutes * 60_000).toISOString();
const channel = (id: string, name: string, kind: ChannelSummary["kind"], unread: number, last: string): ChannelSummary => ({
  id, name, topic: null, kind, visibility: "PUBLIC", is_member: true, member_count: 8, other: null, unread, mentions: unread ? 1 : 0, muted: false,
  last_message: { body: last, author: "Otto", at: ago(5) }, last_message_at: ago(5), archived: false,
}) as unknown as ChannelSummary;
const CHANNELS = [channel("operations", "operations", "CHANNEL", 2, "I opened TIC-00061"), channel("sales", "sales", "CHANNEL", 0, "Northwind signed"), channel("mara", "Mara Manager", "DIRECT", 0, "Thanks!")];

const message = (id: string, name: string, body: string, minutes: number) => ({
  id, resource_type: "channel", resource_id: "operations", parent_id: null, body, author: { id: name, name, avatar_url: null, job_title: null },
  mentions: [], reactions: [], attachments: [], is_internal: false, is_pinned: false, edited_at: null, created_at: ago(minutes), can_edit: false,
}) as unknown as RecordComment;
const START = [
  message("1", "Mara Manager", "Has anyone looked at the Lyon delays?", 18),
  message("2", "Otto Operator", "Yes — the carrier changed on Monday. I opened **TIC-00061** and asked for the new pickup times.", 14),
  message("3", "Ada Administrator", "Thanks Otto. I will put it on tomorrow’s stand-up.", 6),
];

export default function MessagingTemplate() {
  // The open channel is in the address, so Back returns to the previous one.
  const [active, setActive] = useUrlParam<string>("channel", { fallback: "operations" });
  const [messages, setMessages] = useState(START);
  const [draft, setDraft] = useState("");
  const noop = () => undefined;
  const send = () => {
    if (!draft.trim()) return;
    setMessages((before) => [...before, message(String(before.length + 1), "You", draft.trim(), 0)]);
    setDraft("");
  };
  return (
    <div className="nx-ad" style={{ display: "grid", gridTemplateColumns: "minmax(200px, 260px) minmax(0, 1fr)", gap: 14, alignItems: "start" }}>
      <ChannelRail channels={CHANNELS} loading={false} activeId={active} presence={{}} query="" onQuery={noop} onOpen={(id) => setActive(id)} onOpenHit={noop} />
      <Card title={`# ${CHANNELS.find((c) => c.id === active)?.name ?? active}`}>
        {messages.map((item) => (
          <MessageItem key={item.id} comment={item} offered={[]} editing={false} saving={false} canWrite={false}
            onEditStart={noop} onEditCancel={noop} onEditSave={() => Promise.resolve()} onDelete={noop} onReact={noop} />
        ))}
        <div className="nx-ad-bar">
          <Input.TextArea className="nx-ad-grow" value={draft} onChange={(event) => setDraft(event.target.value)} autoSize={{ minRows: 1, maxRows: 4 }} placeholder="Message #operations — @ to mention" aria-label="Message" onPressEnter={(event) => { if (!event.shiftKey) { event.preventDefault(); send(); } }} />
          <Button type="primary" icon={<SendOutlined />} aria-label="Send" onClick={send} />
        </div>
      </Card>
    </div>
  );
}
