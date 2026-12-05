/** Chat channels and messages, and wiki spaces and pages, that the collaboration handlers serve and tests reset. */

import type { ChannelDetail, ChannelSummary } from "@/api/chat";
import type { RecordComment } from "@/api/comments";
import type { DocBlock, DocPage, DocSpace, Revision } from "@/api/docs";

export const NOW = "2026-09-06T12:00:00Z";

export const ME = "00000000-0000-0000-0000-000000000001";

export const MARA = "user-mara";

export const OTTO = "user-otto";

export const people = {
  [ME]: { id: ME, name: "Ada Administrator", avatar_url: null, job_title: "Platform Administrator" },
  [MARA]: { id: MARA, name: "Mara Manager", avatar_url: null, job_title: "Manager" },
  [OTTO]: { id: OTTO, name: "Otto Operator", avatar_url: null, job_title: "Operator" },
};

export function channel(partial: Partial<ChannelDetail> & Pick<ChannelDetail, "id" | "name">): ChannelDetail {
  return {
    topic: null,
    kind: "CHANNEL",
    visibility: "PUBLIC",
    is_member: true,
    member_count: 3,
    other: null,
    unread: 0,
    mentions: 0,
    muted: false,
    last_message: { body: "Hello", author: "Mara Manager", at: NOW },
    last_message_at: NOW,
    archived: false,
    members: [
      { ...people[ME], role: "OWNER", is_me: true },
      { ...people[MARA], role: "MEMBER", is_me: false },
      { ...people[OTTO], role: "MEMBER", is_me: false },
    ],
    created_at: NOW,
    can_manage: true,
    can_post: true,
    ...partial,
  };
}

export function msg(partial: Partial<RecordComment> & Pick<RecordComment, "id" | "body">, channelId = "ch-general"): RecordComment {
  return {
    resource_type: "chat_channel",
    resource_id: channelId,
    parent_id: null,
    author: people[MARA],
    mentions: [],
    reactions: [],
    attachments: [],
    reply_count: 0,
    last_reply_at: null,
    is_internal: false,
    is_pinned: false,
    edited_at: null,
    created_at: "2026-09-06T09:00:00Z",
    can_edit: false,
    ...partial,
  };
}

export let channels: ChannelDetail[] = [];

export let messages: RecordComment[] = [];

export let reads: Record<string, string> = {};

export const collabCalls: Array<{ method: string; path: string; body?: unknown }> = [];

export function seedChat() {
  channels = [
    channel({ id: "ch-general", name: "general", topic: "Company news", unread: 2, mentions: 1 }),
    channel({ id: "ch-eng", name: "engineering", unread: 0 }),
    channel({ id: "ch-lead", name: "leadership", visibility: "PRIVATE", member_count: 2 }),
    channel({ id: "ch-sales", name: "sales", is_member: false, can_manage: false }),
    channel({
      id: "dm-mara",
      name: "Mara Manager",
      kind: "DIRECT",
      visibility: "PRIVATE",
      other: people[MARA],
      member_count: 2,
      unread: 1,
      can_manage: false,
      members: [
        { ...people[ME], is_me: true },
        { ...people[MARA], is_me: false },
      ],
    }),
  ];
  messages = [
    msg({
      id: "m-1",
      body: "Welcome to **#general** — use `threads` for follow-ups.",
      author: people[ME],
      can_edit: true,
      created_at: "2026-09-05T09:00:00Z",
      reactions: [{ emoji: "👍", count: 2, mine: true, people: ["Ada Administrator", "Mara Manager"] }],
      reply_count: 1,
      last_reply_at: "2026-09-05T09:30:00Z",
    }),
    msg({ id: "m-1r", body: "Got it", parent_id: "m-1", created_at: "2026-09-05T09:30:00Z" }),
    msg({
      id: "m-2",
      body: "@Ada Administrator can you confirm the deck?",
      mentions: [ME],
      created_at: "2026-09-06T10:00:00Z",
      attachments: [{ id: "file-1", name: "deck.pdf", size_bytes: 2048, mime_type: "application/pdf" }],
    }),
    msg({ id: "m-3", body: "And the agenda", created_at: "2026-09-06T10:01:00Z" }),
    msg({ id: "d-1", body: "Got a minute?", created_at: "2026-09-06T11:00:00Z" }, "dm-mara"),
  ];
  reads = { "ch-general": "2026-09-06T09:30:00Z" };
}

export function summary(item: ChannelDetail): ChannelSummary {
  const { members: _m, created_at: _c, can_manage: _g, can_post: _p, ...rest } = item;
  return rest;
}

// ── wiki ──────────────────────────────────────────────────────────────────

export let spaces: DocSpace[] = [];

export let pages: DocPage[] = [];

export let revisions: Record<string, Revision[]> = {};

export function space(partial: Partial<DocSpace> & Pick<DocSpace, "id" | "name">): DocSpace {
  return { key: partial.id, description: "About it", icon: "🛠️", color: "#2457D6", kind: "GENERAL", page_count: 2, ...partial };
}

export function page(partial: Partial<DocPage> & Pick<DocPage, "id" | "title">): DocPage {
  return {
    space: spaces[0]!,
    parent_id: null,
    icon: "📄",
    blocks: [],
    version: 1,
    template: null,
    breadcrumbs: [],
    links: [],
    tasks: {},
    event: null,
    created_by: { id: ME, name: "Ada Administrator", avatar_url: null },
    updated_by: { id: MARA, name: "Mara Manager", avatar_url: null },
    created_at: "2026-09-01T09:00:00Z",
    updated_at: "2026-09-05T09:00:00Z",
    can_edit: true,
    can_create_tasks: true,
    ...partial,
  };
}

export function seedDocs() {
  spaces = [
    space({ id: "sp-eng", name: "Engineering" }),
    space({ id: "sp-meet", name: "Meetings", kind: "MEETINGS", icon: "🗓️", page_count: 1 }),
  ];
  const blocks: DocBlock[] = [
    { id: "b1", kind: "heading", text: "How we work", level: 2 },
    { id: "b2", kind: "text", text: "Every change is **reviewed**." },
    { id: "b3", kind: "list", items: ["One", "Two"], ordered: false },
    { id: "b4", kind: "checklist", items: [{ text: "Read this", done: false }] },
    { id: "b5", kind: "quote", text: "Ship it" },
    { id: "b6", kind: "code", text: "ls -la", language: "bash" },
    { id: "b7", kind: "callout", text: "Careful", tone: "warning" },
    { id: "b8", kind: "table", rows: [["What", "Who"], ["Code", "Eng"]], header: true },
    { id: "b9", kind: "divider" },
    { id: "b10", kind: "record", resource_type: "task", resource_id: "task-1", label: "Wire the API" },
  ];
  pages = [
    page({
      id: "pg-handbook",
      title: "Engineering handbook",
      icon: "🛠️",
      blocks,
      links: [{ id: "ln-1", resource_type: "task", resource_id: "task-1", label: "Wire the API", source: "MENTION" }],
    }),
    page({ id: "pg-runbook", title: "On-call runbook", parent_id: "pg-handbook", icon: "🚨", breadcrumbs: [{ id: "pg-handbook", title: "Engineering handbook", icon: "🛠️" }] }),
    page({
      id: "pg-notes",
      title: "Vendor call — 2026-09-05",
      space: spaces[1]!,
      icon: "🗓️",
      template: "meeting",
      event: {
        id: "event-1",
        title: "Vendor call",
        starts_at: "2026-09-05T10:00:00Z",
        ends_at: "2026-09-05T11:00:00Z",
        location: "Room 4",
        participants: [{ user_id: MARA, name: "Mara Manager", response: "ACCEPTED" }],
      },
      blocks: [
        { id: "a1", kind: "action", text: "Send the summary", assignee_id: MARA, due_date: "2026-09-10", task_id: null, done: false },
        { id: "a2", kind: "action", text: "Book follow-up", assignee_id: null, due_date: null, task_id: "task-9", done: false },
      ],
      tasks: { "task-9": { id: "task-9", reference: "TSK-9", title: "Book follow-up", status: "IN_PROGRESS", due_date: null, assignee: "Otto Operator" } },
      links: [{ id: "ln-2", resource_type: "task", resource_id: "task-9", label: "Book follow-up", source: "ACTION" }],
    }),
  ];
  revisions = {
    "pg-handbook": [
      { id: "rv-2", version: 1, title: "Engineering handbook", note: null, author: { id: MARA, name: "Mara Manager", avatar_url: null }, created_at: "2026-09-05T09:00:00Z", blocks: 10, is_current: true },
      { id: "rv-1", version: 0, title: "Old handbook", note: "Created", author: { id: ME, name: "Ada Administrator", avatar_url: null }, created_at: "2026-09-01T09:00:00Z", blocks: 1, is_current: false },
    ],
  };
}

export function resetCollab() {
  seedChat();
  seedDocs();
  collabCalls.length = 0;
}

resetCollab();

export function record(request: Request, body?: unknown) {
  collabCalls.push({ method: request.method, path: new URL(request.url).pathname.replace("/platform", ""), body });
}

export function findPage(id: string) {
  return pages.find((item) => item.id === id);
}
