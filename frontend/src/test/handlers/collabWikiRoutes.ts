/** Mocked API: the wiki — spaces, pages and their history. */

import type { DocPage, TreeItem } from "@/api/docs";
import { http, HttpResponse } from "msw";
import { findPage, ME, NOW, page, pages, record, revisions, space, spaces } from "./collabFixtures";

export const collabWikiHandlers = [
  // ── wiki ────────────────────────────────────────────────────────────────
  http.get("/platform/api/docs/spaces", () => HttpResponse.json({ items: spaces, can_edit: true })),
  http.post("/platform/api/docs/spaces", async ({ request }) => {
    const body = (await request.json()) as { name: string };
    record(request, body);
    const created = space({ id: `sp-${spaces.length + 1}`, name: body.name, page_count: 0 });
    spaces.push(created);
    return HttpResponse.json(created, { status: 201 });
  }),
  http.get("/platform/api/docs/spaces/:id", ({ params }) => {
    const found = spaces.find((item) => item.id === params["id"]);
    if (!found) return HttpResponse.json({ error: "not_found", message: "That space does not exist." }, { status: 404 });
    const items: TreeItem[] = pages
      .filter((item) => item.space.id === found.id)
      .map((item, index) => ({ id: item.id, parent_id: item.parent_id, title: item.title, icon: item.icon, position: index * 1024, updated_at: item.updated_at, is_meeting: Boolean(item.event) }));
    return HttpResponse.json({ space: found, items });
  }),
  http.get("/platform/api/docs/pages", () =>
    HttpResponse.json({
      items: pages.map((item) => ({ id: item.id, title: item.title, icon: item.icon, space: item.space.name, space_id: item.space.id, updated_at: item.updated_at, updated_by: item.updated_by, is_meeting: Boolean(item.event) })),
    }),
  ),
  http.post("/platform/api/docs/pages", async ({ request }) => {
    const body = (await request.json()) as { space_id: string; title?: string; template?: string; parent_id?: string | null };
    record(request, body);
    const created = page({
      id: `pg-${pages.length + 1}`,
      title: body.title || (body.template === "meeting" ? "Meeting notes" : "Untitled"),
      parent_id: body.parent_id ?? null,
      space: spaces.find((item) => item.id === body.space_id) ?? spaces[0]!,
      template: body.template ?? null,
      blocks: [{ id: "n1", kind: "text", text: "" }],
      updated_by: { id: ME, name: "Ada Administrator", avatar_url: null },
    });
    pages.push(created);
    return HttpResponse.json(created, { status: 201 });
  }),
  http.get("/platform/api/docs/search", ({ request }) => {
    const q = (new URL(request.url).searchParams.get("q") ?? "").toLowerCase();
    const items = pages
      .filter((item) => item.title.toLowerCase().includes(q))
      .map((item) => ({ id: item.id, title: item.title, icon: item.icon, space: item.space.name, space_id: item.space.id, updated_at: item.updated_at, snippet: `… ${item.title} …` }));
    return HttpResponse.json({ items, total: items.length, q });
  }),
  http.get("/platform/api/docs/templates", () =>
    HttpResponse.json({
      items: [
        { key: "blank", name: "Blank page", icon: "📄", description: "Start from nothing.", blocks: [] },
        { key: "meeting", name: "Meeting notes", icon: "🗓️", description: "Agenda and action items.", blocks: [] },
        { key: "runbook", name: "Runbook", icon: "🛠️", description: "Symptoms and the fix.", blocks: [] },
      ],
    }),
  ),
  http.get("/platform/api/docs/backlinks", ({ request }) => {
    const id = new URL(request.url).searchParams.get("resource_id");
    const items = pages
      .filter((item) => item.links.some((link) => link.resource_id === id))
      .map((item) => ({ id: item.id, title: item.title, icon: item.icon, space: item.space.name, space_id: item.space.id, updated_at: item.updated_at, source: "MENTION", is_meeting: Boolean(item.event) }));
    return HttpResponse.json({ items, can_edit: true });
  }),
  http.get("/platform/api/docs/meetings", ({ request }) => {
    const id = new URL(request.url).searchParams.get("event_id");
    const items = pages
      .filter((item) => item.event?.id === id)
      .map((item) => ({ id: item.id, title: item.title, updated_at: item.updated_at, created_by: item.created_by, actions: 2, tasks: 1 }));
    return HttpResponse.json({ items, can_edit: true });
  }),
  http.post("/platform/api/docs/meetings", async ({ request }) => {
    const body = (await request.json()) as { event_id: string };
    record(request, body);
    const existing = pages.find((item) => item.event?.id === body.event_id);
    if (existing) return HttpResponse.json({ ...existing, created: false });
    const created = page({ id: `pg-${pages.length + 1}`, title: "Standup — 2026-09-06", space: spaces[1]!, event: { id: body.event_id, title: "Standup", starts_at: NOW, ends_at: NOW, location: null, participants: [] } });
    pages.push(created);
    return HttpResponse.json({ ...created, created: true });
  }),
  http.get("/platform/api/docs/pages/:id", ({ params }) => {
    const found = findPage(String(params["id"]));
    return found ? HttpResponse.json(found) : HttpResponse.json({ error: "not_found", message: "That page does not exist." }, { status: 404 });
  }),
  http.put("/platform/api/docs/pages/:id", async ({ request, params }) => {
    const body = (await request.json()) as Partial<DocPage> & { expected_version?: number };
    record(request, body);
    const found = findPage(String(params["id"]))!;
    if (body.expected_version !== undefined && body.expected_version !== found.version) {
      return HttpResponse.json({ error: "conflict", message: "Somebody else saved this page." }, { status: 409 });
    }
    const { expected_version: _e, ...rest } = body;
    Object.assign(found, rest, { version: found.version + 1 });
    return HttpResponse.json(found);
  }),
  http.delete("/platform/api/docs/pages/:id", ({ request, params }) => {
    record(request);
    // In place: `pages` is the fixtures module's binding, shared with every route.
    pages.splice(0, pages.length, ...pages.filter((item) => item.id !== params["id"]));
    return HttpResponse.json({ deleted: 1, id: params["id"] });
  }),
  http.post("/platform/api/docs/pages/:id/move", async ({ request, params }) => {
    const body = (await request.json()) as { parent_id?: string | null };
    record(request, body);
    const found = findPage(String(params["id"]))!;
    found.parent_id = body.parent_id ?? null;
    return HttpResponse.json({ id: found.id, parent_id: found.parent_id });
  }),
  http.get("/platform/api/docs/pages/:id/revisions", ({ params }) =>
    HttpResponse.json({ items: revisions[String(params["id"])] ?? [], current_version: 1 }),
  ),
  http.get("/platform/api/docs/pages/:id/revisions/:rev", ({ params }) =>
    HttpResponse.json({ id: params["rev"], version: 0, title: "Old handbook", blocks: [{ id: "o1", kind: "text", text: "The first draft" }] }),
  ),
  http.post("/platform/api/docs/pages/:id/revisions/:rev/restore", ({ request, params }) => {
    record(request);
    const found = findPage(String(params["id"]))!;
    Object.assign(found, { title: "Old handbook", blocks: [{ id: "o1", kind: "text", text: "The first draft" }], version: found.version + 1 });
    return HttpResponse.json(found);
  }),
  http.post("/platform/api/docs/pages/:id/links", async ({ request, params }) => {
    const body = (await request.json()) as { resource_type: string; resource_id: string };
    record(request, body);
    const found = findPage(String(params["id"]))!;
    found.links = [...found.links, { id: `ln-${found.links.length + 10}`, resource_type: body.resource_type, resource_id: body.resource_id, label: "Picked record", source: "MANUAL" }];
    return HttpResponse.json({ links: found.links });
  }),
  http.delete("/platform/api/docs/pages/:id/links/:link", ({ request, params }) => {
    record(request);
    const found = findPage(String(params["id"]))!;
    found.links = found.links.filter((item) => item.id !== params["link"]);
    return HttpResponse.json({ links: found.links });
  }),
  http.post("/platform/api/docs/pages/:id/actions", async ({ request, params }) => {
    const body = (await request.json()) as { block_id: string };
    record(request, body);
    const found = findPage(String(params["id"]))!;
    found.blocks = found.blocks.map((block) => (block.id === body.block_id ? { ...block, task_id: "task-new" } : block));
    found.tasks = { ...found.tasks, "task-new": { id: "task-new", reference: "TSK-100", title: "Send the summary", status: "NEW", due_date: "2026-09-10", assignee: "Mara Manager" } };
    return HttpResponse.json(found);
  }),
  http.post("/platform/api/docs/pages/:id/summary", ({ request }) => {
    record(request);
    return HttpResponse.json({ summary: "The team agreed to **ship on Friday**.", page_id: "pg-handbook" });
  }),
];
