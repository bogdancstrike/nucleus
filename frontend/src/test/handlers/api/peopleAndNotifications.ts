/** Mocked API: saved searches, notifications, users, roles, relationships and comments. */

import { http, HttpResponse } from "msw";
import { connectionMap, recordComments, recordNetwork } from "../../fixtures/documentsAndComments";
import { notificationCounts, notificationPage, notificationRows } from "../../fixtures/notificationsAndAudit";
import { recordDetail, recordsByType } from "../../fixtures/records";
import { roleMatrix, userDetail, userPage, userRows } from "../../fixtures/rolesUsersActivity";
import { echo } from "../../fixtures/session";
import { savedViews } from "../../fixtures/views";

export const peopleNotificationHandlers = [
  /**
   * Saved searches, which are also the entity lists' saved views (§5, §46).
   *
   * Empty by default: every list mounts this query, and a fixture that arrived
   * with four views would silently rewrite the address of every entity-page
   * test through the default-on-arrival rule. The tests that are about views
   * hand the fixture in themselves.
   */
  http.get("/platform/api/saved-searches", ({ request }) =>
    echo(request, { items: [], total: 0 }),
  ),
  http.post("/platform/api/saved-searches", async ({ request }) => {
    const body = (await request.json()) as Record<string, unknown>;
    return echo(request, { ...savedViews[0], ...body, id: "5a5e0001-0000-0000-0000-0000000000ff" }, 201);
  }),
  http.put("/platform/api/saved-searches/:searchId", async ({ request, params }) => {
    const body = (await request.json()) as Record<string, unknown>;
    const existing = savedViews.find((view) => view.id === params.searchId) ?? savedViews[0];
    return echo(request, { ...existing, ...body });
  }),
  http.get("/platform/api/saved-searches/:searchId", ({ request, params }) => {
    const existing = savedViews.find((view) => view.id === params.searchId);
    return existing
      ? echo(request, existing)
      : echo(request, { error: "not_found", message: "No such saved search.", details: {} }, 404);
  }),
  http.get("/platform/notifications/counts", ({ request }) => echo(request, notificationCounts)),
  http.get("/platform/notifications", ({ request }) => {
    // The handler honours the filters the page sends, so a test that asserts
    // "unread only shows two rows" is asserting the request the page made
    // rather than a fixture that happens to be short.
    const query = new URL(request.url).searchParams;
    const read = query.get("read") ?? "all";
    const grouped = query.get("group") === "true";
    const category = query.get("category")?.split(",").filter(Boolean) ?? [];

    let items = notificationRows.filter((row) => {
      if (read === "unread" && row.is_read) return false;
      if (read === "read" && !row.is_read) return false;
      if (category.length && !category.includes(row.category)) return false;
      return true;
    });

    if (grouped) {
      items = items.map((row) => ({ ...row, group_count: 4, group_unread: 2 }));
    }
    return echo(request, notificationPage(items, { grouped }));
  }),
  http.put("/platform/notifications/:id", async ({ request, params }) => {
    const body = (await request.json()) as { is_read?: boolean };
    const row = notificationRows.find((item) => item.id === params["id"]) ?? notificationRows[0]!;
    return echo(request, { ...row, is_read: body.is_read !== false });
  }),
  http.delete("/platform/notifications/:id", ({ request, params }) =>
    echo(request, { deleted: String(params["id"]) }),
  ),
  http.post("/platform/notifications/read-all", ({ request }) =>
    echo(request, { marked: 2, read_at: "2026-09-03T12:00:00Z" }),
  ),
  http.get("/platform/admin/users", ({ request }) => {
    const query = new URL(request.url).searchParams;
    const role = query.get("role_code");
    const term = (query.get("q") ?? "").toLowerCase();
    const items = userRows.filter(
      (row) =>
        (!role || row.role_code === role) &&
        (!term || row.full_name.toLowerCase().includes(term) || row.email.includes(term)),
    );
    return echo(request, userPage(items));
  }),
  http.get("/platform/admin/users/:id", ({ request }) => echo(request, userDetail)),
  http.put("/platform/admin/users/:id", async ({ request }) => {
    const body = (await request.json()) as { status?: string; role_code?: string };
    return echo(request, { ...userDetail, ...body });
  }),
  http.post("/platform/admin/users/:id/impersonate", ({ request, params }) =>
    echo(request, {
      id: String(params["id"]),
      username: "user",
      full_name: "Uma User",
      email: "uma@nucleus.example",
      role: "VIEWER",
      started_by: "Ada Administrator",
    }),
  ),
  http.get("/platform/admin/roles", ({ request }) => echo(request, roleMatrix)),
  http.post("/platform/admin/roles", async ({ request }) => {
    const body = (await request.json()) as Record<string, unknown>;
    // Narrowed rather than stringified: `String(unknown)` renders an object as
    // "[object Object]", which is a fixture that answers nonsense.
    const text = (value: unknown) => (typeof value === "string" ? value : "");
    const created = {
      ...roleMatrix.items[0]!,
      id: `role-${roleMatrix.items.length + 1}`,
      code: text(body["code"]),
      name: text(body["name"]),
      description: text(body["description"]),
      permissions: Array.isArray(body["permissions"]) ? (body["permissions"] as string[]) : [],
      user_count: 0,
      // Never a system role, whatever was asked for — the server decides this.
      is_system: false,
      is_yours: false,
    };
    roleMatrix.items.push(created);
    return HttpResponse.json(created, { status: 201 });
  }),
  http.delete("/platform/admin/roles/:code", ({ request, params }) => {
    const at = roleMatrix.items.findIndex((item) => item.code === String(params["code"]));
    const role = roleMatrix.items[at];
    if (!role) return HttpResponse.json({ message: "not found" }, { status: 404 });
    if (role.is_system) {
      return HttpResponse.json(
        { message: `${role.name} is a built-in role.` },
        { status: 409 },
      );
    }
    roleMatrix.items.splice(at, 1);
    return echo(request, { deleted: true, code: role.code });
  }),
  http.put("/platform/admin/roles/:code", async ({ request, params }) => {
    const body = (await request.json()) as { permissions?: string[] };
    const role =
      roleMatrix.items.find((item) => item.code === params["code"]) ?? roleMatrix.items[0]!;
    return echo(request, { ...role, permissions: body.permissions ?? role.permissions });
  }),
  // Before the `:type/:id` rule below, or "network" is read as a resource type.
  http.get("/platform/api/relationships/network", ({ request }) => {
    const focus = new URL(request.url).searchParams.get("focus") ?? "customer";
    return echo(request, {
      ...recordNetwork,
      focus: { key: focus, label: focus === "project" ? "Projects" : "Customers" },
    });
  }),
  http.get("/platform/api/relationships/overview", ({ request }) => echo(request, connectionMap)),
  // Keyed on the type, because three detail pages now read three different
  // shapes: a handler that answered a task to all of them would let the ticket
  // console draw a task and still pass.
  http.get("/platform/api/records/:type/:id", ({ request, params }) =>
    echo(request, recordsByType[String(params["type"])] ?? recordDetail),
  ),
  http.get("/platform/api/comments", ({ request }) => {
    const query = new URL(request.url).searchParams;
    const items = recordComments.filter(
      (item) =>
        item["resource_type"] === query.get("resource_type") &&
        item["resource_id"] === query.get("resource_id"),
    );
    return echo(request, {
      items,
      total: items.length,
      resource_type: query.get("resource_type") ?? "",
      resource_id: query.get("resource_id") ?? "",
      can_comment: true,
    });
  }),
  http.post("/platform/api/comments", async ({ request }) => {
    const body = (await request.json()) as Record<string, unknown>;
    const created = {
      ...recordComments[0],
      ...body,
      id: `comment-${recordComments.length + 1}`,
      parent_id: body["parent_id"] ?? null,
      author: { id: "user-1", name: "Ada Administrator", avatar_url: null, job_title: "Platform" },
      edited_at: null,
      created_at: "2026-09-06T12:00:00Z",
      can_edit: true,
    };
    recordComments.push(created);
    return HttpResponse.json(created, { status: 201 });
  }),
  http.put("/platform/api/comments/:id", async ({ request, params }) => {
    const body = (await request.json()) as { body: string };
    const index = recordComments.findIndex((item) => item["id"] === params["id"]);
    const updated = {
      ...recordComments[Math.max(index, 0)],
      body: body.body,
      edited_at: "2026-09-06T12:05:00Z",
    };
    if (index >= 0) recordComments[index] = updated;
    return HttpResponse.json(updated);
  }),
  http.delete("/platform/api/comments/:id", ({ params }) => {
    const index = recordComments.findIndex((item) => item["id"] === params["id"]);
    if (index >= 0) recordComments.splice(index, 1);
    return HttpResponse.json({ deleted: true, id: params["id"] });
  }),
];
