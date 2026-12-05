/** Mocked API: announcements, tags and comparison. */

import { http, HttpResponse } from "msw";
import { announcementCategories, announcements } from "../../fixtures/announcementsAndKanban";
import { recordTags } from "../../fixtures/documentsAndComments";
import { explorerCatalogue } from "../../fixtures/explorerCatalogue";
import { tagVocabulary } from "../../fixtures/rolesUsersActivity";
import { currentUser, echo } from "../../fixtures/session";

export const noticeTagHandlers = [
  http.get("/platform/api/announcements", ({ request }) => {
    const url = new URL(request.url);
    const category = url.searchParams.get("category") ?? "";
    const history = url.searchParams.get("include_expired") === "true";
    // `unread` is honoured, like the server's, because the shell's banner asks
    // for exactly that — a handler that ignored it would let the banner pass a
    // test while showing a notice the reader has already dismissed.
    const unread = url.searchParams.get("unread") === "true";
    const items = announcements.filter(
      (item) =>
        (history ? true : item["is_live"]) &&
        (!category || item["category"] === category) &&
        (!unread || !item["read_at"]),
    );
    return echo(request, {
      items,
      total: items.length,
      page: 1,
      page_size: 25,
      pages: 1,
      categories: announcementCategories(),
      unread: announcements.filter((item) => item["is_live"] && !item["read_at"]).length,
      can_manage: true,
      category,
      include_expired: history,
    });
  }),
  http.get("/platform/api/announcements/drafts", ({ request }) =>
    echo(request, {
      items: announcements.map((item) => ({
        ...item,
        reach: { read: 12, acknowledged: 4 },
      })),
      total: announcements.length,
      page: 1,
      page_size: 25,
      pages: 1,
      statuses: ["DRAFT", "SCHEDULED", "PUBLISHED", "ARCHIVED"],
      status: new URL(request.url).searchParams.get("status") ?? "",
      can_manage: true,
    }),
  ),
  http.post("/platform/api/announcements/:id/receipt", async ({ params, request }) => {
    const body = (await request.json()) as { acknowledged?: boolean };
    const notice = announcements.find((item) => item["id"] === params["id"]);
    if (!notice) return new HttpResponse(null, { status: 404 });
    // Idempotent, like the server: a page that marks on render sends this more
    // than once and the first timestamp has to survive.
    notice["read_at"] = notice["read_at"] ?? "2026-09-08T10:00:00Z";
    if (body.acknowledged) {
      notice["acknowledged_at"] = notice["acknowledged_at"] ?? "2026-09-08T10:00:00Z";
    }
    return echo(request, notice);
  }),
  http.post("/platform/api/announcements", async ({ request }) => {
    const body = (await request.json()) as Record<string, unknown>;
    const created = {
      ...announcements[0],
      ...body,
      id: `notice-${announcements.length + 1}`,
      category_label: "News",
      reach: { read: 0, acknowledged: 0 },
    };
    announcements.push(created);
    return HttpResponse.json(created, { status: 201 });
  }),
  http.put("/platform/api/announcements/:id", async ({ params, request }) => {
    const body = (await request.json()) as Record<string, unknown>;
    const notice = announcements.find((item) => item["id"] === params["id"]);
    if (!notice) return new HttpResponse(null, { status: 404 });
    Object.assign(notice, body);
    return echo(request, notice);
  }),
  http.delete("/platform/api/announcements/:id", ({ params, request }) => {
    const index = announcements.findIndex((item) => item["id"] === params["id"]);
    if (index >= 0) announcements.splice(index, 1);
    return echo(request, { id: params["id"], deleted: true });
  }),
  // ── tags (§37) ───────────────────────────────────────────────────────
  //
  // A used tag, an unused one and a system one — the three rows the manager
  // draws differently. A fixture of interchangeable tags would leave the
  // "on nothing" branch and the system refusals untested.
  http.get("/platform/tags", ({ request }) =>
    echo(request, {
      items: tagVocabulary,
      total: tagVocabulary.length,
      categories: [
        { value: "GENERAL", count: 1 },
        { value: "PRIORITY", count: 1 },
        { value: "GOVERNANCE", count: 1 },
      ],
      can_manage: currentUser.permissions.includes("tags.manage"),
      limit_per_record: 12,
      taggable: ["customer", "device", "order", "project", "task", "ticket"],
    }),
  ),
  http.post("/platform/tags", async ({ request }) => {
    const body = (await request.json()) as { name?: string };
    return echo(request, {
      id: "tag-new", name: String(body.name ?? "new"), slug: "new",
      color: "#64748b", description: "", category: "GENERAL",
      usage_count: 0, is_system: false,
    });
  }),
  http.put("/platform/tags/:tagId", async ({ params, request }) => {
    const body = (await request.json()) as { name?: string };
    const found = tagVocabulary.find((tag) => tag.id === String(params["tagId"]));
    return echo(request, { ...found, name: String(body.name ?? found?.name ?? "") });
  }),
  http.delete("/platform/tags/:tagId", ({ params, request }) => {
    const found = tagVocabulary.find((tag) => tag.id === String(params["tagId"]));
    return echo(request, {
      id: String(params["tagId"]), deleted: true,
      name: found?.name ?? "tag", records: found?.usage_count ?? 0,
    });
  }),
  http.get("/platform/api/records/:resourceType/:recordId/tags", ({ params, request }) =>
    echo(request, {
      resource_type: String(params["resourceType"]),
      resource_id: String(params["recordId"]),
      items: tagVocabulary.filter((tag) => recordTags.has(tag.name)),
      can_apply: currentUser.permissions.includes("records.update"),
      limit: 12,
    }),
  ),
  http.put("/platform/api/records/:resourceType/:recordId/tags", async ({ params, request }) => {
    const body = (await request.json()) as { tags?: string[] };
    // Written to the store, not merely echoed. A write path that only answers
    // with what it was asked leaves the *next* GET disagreeing with it — which
    // is exactly what a page does after a record write now that every view of
    // the record is re-read (§9, §73), and a handler that could not survive
    // that was a handler asserting the request rather than the result.
    recordTags.clear();
    for (const name of body.tags ?? []) recordTags.add(name);
    return echo(request, {
      resource_type: String(params["resourceType"]),
      resource_id: String(params["recordId"]),
      items: tagVocabulary.filter((tag) => recordTags.has(tag.name)),
      can_apply: true,
      limit: 12,
    });
  }),
  // ── comparison (§47) ─────────────────────────────────────────────────
  //
  // Answers about the ids it is *given*, with one field agreeing and one
  // differing — the two shapes the page draws differently. A fixed body would
  // let the page mark the wrong rows and pass, and a body where everything
  // differs would leave the "identical" branch untested.
  http.get("/platform/api/records/:resourceType/compare", ({ params, request }) => {
    const ids = (new URL(request.url).searchParams.get("ids") ?? "")
      .split(",")
      .map((piece) => piece.trim())
      .filter(Boolean);
    const key = String(params["resourceType"]);
    const resource = explorerCatalogue.items.find((item) => item.key === key);

    return echo(request, {
      resource_type: key,
      resource_label: resource?.label ?? "Records",
      path: resource?.path ?? `/${key}s`,
      records: ids.map((id, index) => ({
        id,
        title: `REC-0000${index + 1}`,
        path: `${resource?.path ?? ""}/${id}`,
        status: index === 0 ? "CONFIRMED" : "CANCELLED",
      })),
      fields: [
        {
          name: "status", label: "Status", kind: "enum",
          values: ids.map((_id, index) => (index === 0 ? "CONFIRMED" : "CANCELLED")),
          differs: ids.length > 1,
        },
        {
          name: "channel", label: "Channel", kind: "enum",
          values: ids.map(() => "PORTAL"),
          differs: false,
        },
        {
          name: "total", label: "Total", kind: "number",
          values: ids.map((_id, index) => 100 * (index + 1)),
          differs: ids.length > 1,
        },
      ],
      differing: ids.length > 1 ? 2 : 0,
      same: 1,
      limit: 5,
    });
  }),
];
