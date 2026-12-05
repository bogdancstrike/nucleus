/** Mocked API: chat channels and conversations. */

import type { ChannelDetail } from "@/api/chat";
import { http, HttpResponse } from "msw";
import { channel, channels, MARA, ME, messages, msg, NOW, OTTO, people, reads, record, summary } from "./collabFixtures";

export const collabChatHandlers = [
  // ── chat ────────────────────────────────────────────────────────────────
  http.get("/platform/api/chat/channels", () =>
    HttpResponse.json({
      items: channels.filter((item) => !item.archived).map(summary),
      unread_total: channels.reduce((sum, item) => sum + item.unread, 0),
      mention_total: 1,
      can_create: true,
    }),
  ),
  http.post("/platform/api/chat/channels", async ({ request }) => {
    const body = (await request.json()) as { name: string; topic?: string; visibility?: string };
    record(request, body);
    const created = channel({ id: `ch-${channels.length + 1}`, name: body.name, topic: body.topic ?? null, visibility: (body.visibility as "PUBLIC") ?? "PUBLIC", unread: 0 });
    channels.push(created);
    return HttpResponse.json(created, { status: 201 });
  }),
  http.post("/platform/api/chat/direct", async ({ request }) => {
    record(request, await request.json());
    return HttpResponse.json(channels.find((item) => item.id === "dm-mara"));
  }),
  http.get("/platform/api/chat/search", ({ request }) => {
    const q = new URL(request.url).searchParams.get("q") ?? "";
    const items = messages
      .filter((item) => item.body.toLowerCase().includes(q.toLowerCase()))
      .map((item) => ({
        id: item.id,
        channel_id: item.resource_id,
        channel_name: channels.find((c) => c.id === item.resource_id)?.name ?? "",
        channel_kind: channels.find((c) => c.id === item.resource_id)?.kind ?? "CHANNEL",
        parent_id: item.parent_id,
        body: item.body,
        author: item.author.name,
        created_at: item.created_at,
      }));
    return HttpResponse.json({ items, total: items.length, q });
  }),
  http.get("/platform/api/chat/presence", () =>
    HttpResponse.json({ statuses: { [ME]: "online", [MARA]: "online", [OTTO]: "away" } }),
  ),
  http.post("/platform/api/chat/presence", async ({ request }) => {
    const body = (await request.json()) as { status: string };
    record(request, body);
    return HttpResponse.json({ user_id: ME, status: body.status });
  }),
  http.get("/platform/api/chat/channels/:id", ({ params }) => {
    const found = channels.find((item) => item.id === params["id"]);
    return found ? HttpResponse.json(found) : HttpResponse.json({ error: "not_found", message: "That conversation does not exist." }, { status: 404 });
  }),
  http.put("/platform/api/chat/channels/:id", async ({ request, params }) => {
    const body = (await request.json()) as Partial<ChannelDetail>;
    record(request, body);
    const found = channels.find((item) => item.id === params["id"])!;
    Object.assign(found, body);
    return HttpResponse.json(found);
  }),
  http.delete("/platform/api/chat/channels/:id", ({ request, params }) => {
    record(request);
    const found = channels.find((item) => item.id === params["id"])!;
    found.archived = true;
    return HttpResponse.json({ archived: true, id: found.id });
  }),
  http.post("/platform/api/chat/channels/:id/join", ({ request, params }) => {
    record(request);
    const found = channels.find((item) => item.id === params["id"])!;
    found.is_member = true;
    return HttpResponse.json(found);
  }),
  http.post("/platform/api/chat/channels/:id/leave", ({ request, params }) => {
    record(request);
    const found = channels.find((item) => item.id === params["id"])!;
    found.is_member = false;
    return HttpResponse.json({ left: true, id: found.id });
  }),
  http.post("/platform/api/chat/channels/:id/members", async ({ request, params }) => {
    record(request, await request.json());
    return HttpResponse.json(channels.find((item) => item.id === params["id"]));
  }),
  http.delete("/platform/api/chat/channels/:id/members/:user", ({ request, params }) => {
    record(request);
    const found = channels.find((item) => item.id === params["id"])!;
    found.members = found.members.filter((member) => member.id !== params["user"]);
    return HttpResponse.json(found);
  }),
  // ── conversations (chat channels; records fall through) ────────────────
  http.post("/platform/api/comments/read", async ({ request }) => {
    const body = (await request.json()) as { resource_id: string };
    record(request, body);
    return HttpResponse.json({ last_read_at: NOW, resource_id: body.resource_id });
  }),
  http.post("/platform/api/comments/typing", async ({ request }) => {
    record(request, await request.json());
    return HttpResponse.json({ sent: true });
  }),
  http.post("/platform/api/comments/:id/reactions", async ({ request, params }) => {
    const body = (await request.json()) as { emoji: string };
    record(request, body);
    const found = messages.find((item) => item.id === params["id"]);
    if (!found) return HttpResponse.json({ id: params["id"], reactions: [{ emoji: body.emoji, count: 1, mine: true, people: ["Ada Administrator"] }] });
    const existing = found.reactions?.find((item) => item.emoji === body.emoji);
    if (existing?.mine) {
      existing.count -= 1;
      existing.mine = false;
      found.reactions = found.reactions!.filter((item) => item.count > 0);
    } else if (existing) {
      existing.count += 1;
      existing.mine = true;
    } else {
      found.reactions = [...(found.reactions ?? []), { emoji: body.emoji, count: 1, mine: true, people: ["Ada Administrator"] }];
    }
    return HttpResponse.json(found);
  }),
  http.get("/platform/api/comments", ({ request }) => {
    const query = new URL(request.url).searchParams;
    if (query.get("resource_type") !== "chat_channel") return undefined;
    const id = query.get("resource_id") ?? "";
    const parent = query.get("parent_id");
    const all = messages.filter((item) => item.resource_id === id);
    const items = parent ? all.filter((item) => item.parent_id === parent) : all.filter((item) => !item.parent_id);
    return HttpResponse.json({
      items,
      total: items.length,
      has_more: query.get("limit") === "50" && id === "ch-general",
      resource_type: "chat_channel",
      resource_id: id,
      can_comment: true,
      reads: [{ user_id: MARA, name: "Mara Manager", avatar_url: null, last_read_at: "2026-09-06T12:00:00Z" }],
      my_last_read_at: reads[id] ?? null,
      reactions: ["👍", "❤️", "🎉", "😄"],
    });
  }),
  http.post("/platform/api/comments", async ({ request }) => {
    const body = (await request.clone().json()) as { resource_type: string; resource_id: string; body: string; parent_id?: string; mention_ids?: string[]; attachment_ids?: string[] };
    if (body.resource_type !== "chat_channel") return undefined;
    record(request, body);
    const created = msg(
      { id: `m-${messages.length + 10}`, body: body.body, parent_id: body.parent_id ?? null, author: people[ME], can_edit: true, created_at: NOW, mentions: body.mention_ids ?? [] },
      body.resource_id,
    );
    messages.push(created);
    return HttpResponse.json(created, { status: 201 });
  }),
];
