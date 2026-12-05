import type { ChannelSummary } from "@/api/chat";
import type { RecordComment } from "@/api/comments";
import { ChannelRail } from "@/components/collab/ChannelRail";
import { MessageItem } from "@/components/collab/MessageItem";
import "@/styles/collab.css";

import { PreviewStage } from "./PreviewStage";

const ago = (minutes: number) => new Date(Date.now() - minutes * 60_000).toISOString();
const channel = (id: string, name: string, kind: ChannelSummary["kind"], unread: number, last: string): ChannelSummary => ({
  id, name, topic: null, kind, visibility: "PUBLIC", is_member: true, member_count: 8, other: null, unread, mentions: unread ? 1 : 0, muted: false,
  last_message: { body: last, author: "Otto", at: ago(5) }, last_message_at: ago(5), archived: false,
});
const CHANNELS = [channel("ops", "operations", "CHANNEL", 2, "I opened TIC-00061"), channel("sales", "sales", "CHANNEL", 0, "Northwind signed"), channel("mara", "Mara Manager", "DIRECT", 0, "Thanks!")];

const message = (id: string, name: string, body: string, minutes: number): RecordComment => ({
  id, resource_type: "channel", resource_id: "ops", parent_id: null, body, author: { id: name, name, avatar_url: null, job_title: null },
  mentions: [], reactions: [], attachments: [], is_internal: false, is_pinned: false, edited_at: null, created_at: ago(minutes),
}) as unknown as RecordComment;
const MESSAGES = [
  message("1", "Mara Manager", "Has anyone looked at the Lyon delays?", 18),
  message("2", "Otto Operator", "Yes — the carrier changed on Monday. I opened **TIC-00061** and asked them for the new pickup times.", 14),
  message("3", "Ada Administrator", "Thanks Otto. @Mara I will put it on tomorrow’s stand-up.", 6),
];

/** Team chat: the real channel rail beside a channel's real messages. */
export default function ChatPreview() {
  const noop = () => undefined;
  return (
    <PreviewStage>
      <div className="nx-ob-stage-split">
        <ChannelRail channels={CHANNELS} loading={false} activeId="ops" presence={{}} query="" onQuery={noop} onOpen={noop} onOpenHit={noop} />
        <div className="nx-ob-stage-thread">
          <h3># operations</h3>
          {MESSAGES.map((item) => (
            <MessageItem key={item.id} comment={item} offered={[]} editing={false} saving={false} canWrite={false}
              onEditStart={noop} onEditCancel={noop} onEditSave={() => Promise.resolve()} onDelete={noop} onReact={noop} />
          ))}
        </div>
      </div>
    </PreviewStage>
  );
}
