/** Mocked API: profiles, activity, metadata, health, the dashboard summary and files. */

import { asText } from "@/lib/text";
import { http, HttpResponse } from "msw";
import { fileFolders, storedFiles } from "../../fixtures/dashboardsAndFiles";
import { explorerCatalogue } from "../../fixtures/explorerCatalogue";
import { globalResults } from "../../fixtures/explorerResults";
import { ACTIVITY_KINDS, activityEntries } from "../../fixtures/rolesUsersActivity";
import { appMeta, currentUser, echo, healthSnapshot } from "../../fixtures/session";
import { dashboardSummary } from "../../fixtures/views";

export const profileFileHandlers = [
  // ── profile (§40, §41) ───────────────────────────────────────────────
  //
  // Answers for *whoever is asked about*, so a test can check that a
  // colleague's page withholds what the reader may not see. A handler with one
  // fixed body would let the page draw the administrator's own access under
  // somebody else's name and pass.
  http.get("/platform/api/profile/:userId?", ({ params, request }) => {
    const asked = params["userId"] ? String(params["userId"]) : currentUser.user.id;
    const mine = asked === currentUser.user.id;
    const person = mine
      ? currentUser.user
      : { ...currentUser.user, id: asked, full_name: "Mara Manager", initials: "MM",
          username: "manager", job_title: "Delivery Manager" };
    // The viewer's own permissions decide what is shown, the way the server
    // decides it — so a test that strips `users.view` sees the withholding.
    const permissions = new Set(currentUser.permissions);
    const contact = mine || permissions.has("users.view");
    const activity = mine || permissions.has("audit.view");

    return echo(request, {
      is_me: mine,
      user: {
        id: person.id,
        full_name: person.full_name,
        initials: person.initials,
        username: person.username,
        avatar_url: null,
        job_title: person.job_title,
        status: "ACTIVE",
        ...(contact ? { email: `${person.username}@nucleus.example`, phone: "" } : {}),
      },
      role: { code: "ADMINISTRATOR", name: "Administrator", color: "#dc2626",
              description: "Unrestricted access." },
      organization: { id: "org-1", name: "Northwind Partners" },
      department: { id: "dep-1", name: "Operations" },
      team: { id: "team-1", name: "Team Atlas" },
      manager: null,
      joined_at: "2024-02-01T09:00:00Z",
      last_login_at: "2026-09-03T08:15:00Z",
      login_count: contact ? 412 : null,
      locale: "en-GB",
      timezone: "Europe/Bucharest",
      mfa_enabled: true,
      visibility: { contact, access: contact, activity },
      groups: contact
        ? [{ id: "grp-1", name: "Platform owners", kind: "SECURITY",
             permissions: ["records.export"] }]
        : [],
      access: contact
        ? {
            role_permissions: ["records.view", "users.view"],
            group_permissions: { "Platform owners": ["records.export"] },
            effective: ["records.export", "records.view", "users.view"],
            effective_labels: ["Export records", "View records", "View users"],
            from_groups_only: ["records.export"],
          }
        : null,
      stats: [
        { key: "open_tasks", label: "Tasks in hand", value: 7,
          link: `/tasks?f.assignee_id=${person.id}`, hint: "Assigned and not finished" },
        { key: "done_tasks", label: "Tasks completed", value: 41,
          link: `/tasks?f.assignee_id=${person.id}&f.status=DONE` },
        { key: "open_tickets", label: "Tickets in hand", value: 3,
          link: `/tickets?f.assignee_id=${person.id}` },
        { key: "resolved_tickets", label: "Tickets resolved", value: 88,
          link: `/tickets?f.assignee_id=${person.id}&f.status=RESOLVED` },
        { key: "projects", label: "Projects owned", value: 2,
          link: `/projects?f.owner_id=${person.id}`, hint: "Active, as owner" },
      ],
      throughput: Array.from({ length: 13 }, (_, index) => ({
        bucket: `2026-06-${String(index + 1).padStart(2, "0")}T00:00:00Z`,
        value: index % 4,
      })),
      heatmap: Array.from({ length: 7 * 24 }, (_, index) => ({
        day: Math.floor(index / 24),
        hour: index % 24,
        value: index % 9 === 0 ? index % 5 : 0,
      })),
      touches: [
        { name: "task", value: 120 },
        { name: "ticket", value: 64 },
        { name: "project", value: 12 },
      ],
      ...(activity
        ? {
            recent_activity: [
              { id: "act-1", action: "UPDATE", kind: "RECORD", resource_type: "task",
                resource_id: "task-1", resource_label: "TSK-00001",
                summary: "moved TSK-00001 to IN_PROGRESS",
                occurred_at: "2026-09-03T09:00:00Z" },
            ],
          }
        : {}),
    });
  }),
  http.get("/platform/api/activity", ({ request }) => {
    const url = new URL(request.url);
    const kind = url.searchParams.get("kind") ?? "";
    const resourceType = url.searchParams.get("resource_type") ?? "";
    const actorId = url.searchParams.get("actor_id") ?? "";
    const items = activityEntries.filter(
      (entry) =>
        (!kind || entry.kind === kind) &&
        (!resourceType || entry.resource_type === resourceType) &&
        (!actorId || entry.actor.id === actorId),
    );
    const matched = ACTIVITY_KINDS.reduce((sum, entry) => sum + entry.count, 0);
    return echo(request, {
      items,
      total: items.length,
      page: Number(url.searchParams.get("page") ?? 1),
      page_size: 50,
      pages: 1,
      // Unchanged by the kind filter, as the server leaves them: a strip whose
      // numbers move when it is used cannot be used to compare.
      kinds: ACTIVITY_KINDS,
      kind,
      resource_type: resourceType,
      actor_id: actorId,
      period: url.searchParams.get("period") ?? "last_30_days",
      matched,
    });
  }),
  http.get("/platform/meta/app", ({ request }) => echo(request, appMeta)),
  http.get("/platform/api/search/global", ({ request }) =>
    echo(request, { ...globalResults, query: new URL(request.url).searchParams.get("q") ?? "" }),
  ),
  http.get("/platform/api/me", ({ request }) => echo(request, currentUser)),
  http.put("/platform/api/me", async ({ request }) => {
    const body = (await request.json()) as {
      preferences: Record<string, Record<string, unknown>>;
    };
    // Merged per *section*, the way the server merges it: a page that sends
    // `{formats: {date: …}}` must get the other two formats back untouched,
    // and a handler that replaced the section would hide that bug.
    const merged = { ...currentUser.preferences } as Record<string, Record<string, unknown>>;
    for (const [section, values] of Object.entries(body.preferences)) {
      merged[section] = { ...merged[section], ...values };
    }
    return echo(request, { preferences: merged });
  }),
  http.get("/platform/health/status", ({ request }) => echo(request, healthSnapshot)),
  http.get("/platform/health/history", ({ request }) => {
    const period = new URL(request.url).searchParams.get("period") ?? "1d";
    // Points that follow the window asked for, so a test that changes the
    // period can assert the page redrew rather than merely re-rendered.
    const hours = { "8h": 8, "1d": 24, "7d": 24 * 7, "30d": 24 * 30 }[period] ?? 24;
    const now = Date.parse("2026-09-06T12:00:00Z");
    const series = Array.from({ length: Math.min(hours, 24) }, (_value, index) => ({
      at: new Date(now - (index + 1) * 3_600_000).toISOString(),
      // One period of trouble, in the middle, so the incident list has
      // something to collapse and the band something to colour.
      status: index === 5 || index === 6 ? "DEGRADED" : "HEALTHY",
      latency_ms: index === 5 || index === 6 ? 420 : 24,
    })).reverse();

    return echo(request, {
      period,
      from: new Date(now - hours * 3_600_000).toISOString(),
      to: new Date(now).toISOString(),
      periods: ["8h", "1d", "7d", "30d"],
      services: [
        {
          key: "postgres",
          name: "PostgreSQL",
          category: "DATABASE",
          status: "HEALTHY",
          latency_ms: 12,
          uptime_percent: 99.98,
          message: null,
          last_checked_at: new Date(now).toISOString(),
          series,
          incidents: [
            {
              status: "DEGRADED",
              started_at: series[Math.max(series.length - 7, 0)]!.at,
              ended_at: series[Math.max(series.length - 6, 0)]!.at,
              points: 2,
            },
          ],
          window_uptime_percent: 91.67,
        },
      ],
      counts: { services: 1, healthy_now: 1, incidents: 1 },
    });
  }),
  http.get("/platform/dashboard/summary", ({ request }) => echo(request, dashboardSummary)),
  http.get("/platform/api/explorer/catalog", ({ request }) => echo(request, explorerCatalogue)),
  http.get("/platform/api/files/tree", ({ request }) =>
    echo(request, {
      folders: fileFolders,
      unfiled: { file_count: 0, total_bytes: 0 },
      store: "object",
      max_upload_bytes: 512 * 1024 * 1024,
      refused_extensions: ["exe", "sh"],
      can_manage: true,
    }),
  ),
  http.get("/platform/api/files", ({ request }) => {
    const url = new URL(request.url);
    const folder = url.searchParams.get("folder_id");
    const term = (url.searchParams.get("q") ?? "").toLowerCase();
    const items = storedFiles.filter(
      (file) =>
        (!folder || folder === "unfiled"
          ? file["folder_id"] === null
          : file["folder_id"] === folder) &&
        (!term || String(file["name"]).toLowerCase().includes(term)),
    );
    return echo(request, {
      items, total: items.length, page: 1, page_size: 50, pages: 1,
    });
  }),
  http.post("/platform/api/files", async ({ request }) => {
    const body = (await request.json()) as Record<string, unknown>;
    const created = {
      ...storedFiles[0],
      id: `file-${storedFiles.length + 1}`,
      name: String(body["name"]),
      size_bytes: Number(body["size_bytes"] ?? 0),
      folder_id: (body["folder_id"] as string | null) ?? null,
      // `UPLOADING` until confirmed — the state the page has to show.
      status: "UPLOADING",
      download_count: 0,
    };
    storedFiles.push(created);
    return HttpResponse.json(
      {
        file: created,
        upload: {
          url: "https://storage.example/nucleus/generated-key",
          method: "PUT",
          expires_in: 900,
          headers: { "Content-Type": asText(body["mime_type"]) },
        },
      },
      { status: 201 },
    );
  }),
  http.post("/platform/api/files/:id/confirm", ({ params }) => {
    const file = storedFiles.find((item) => item["id"] === String(params["id"]));
    if (file) file["status"] = "READY";
    return HttpResponse.json(file);
  }),
  http.get("/platform/api/files/:id", ({ request, params }) => {
    const file = storedFiles.find((item) => item["id"] === String(params["id"]));
    // `?inline=true` is a *look*, and the server does not count one as a
    // download — a handler that counted both would let the preview inflate
    // the number beside the file.
    const inline = new URL(request.url).searchParams.get("inline") === "true";
    if (file && !inline) file["download_count"] = Number(file["download_count"]) + 1;
    return echo(request, {
      file,
      download: {
        url: inline
          ? "https://storage.example/nucleus/generated-key?signed=1&inline=1"
          : "https://storage.example/nucleus/generated-key?signed=1",
        method: "GET",
        expires_in: 900,
      },
    });
  }),
  http.put("/platform/api/files/:id", async ({ request, params }) => {
    const body = (await request.json()) as Record<string, unknown>;
    const file = storedFiles.find((item) => item["id"] === String(params["id"]));
    if (file) Object.assign(file, body);
    return HttpResponse.json(file);
  }),
  http.delete("/platform/api/files/:id", ({ params }) => {
    const index = storedFiles.findIndex((item) => item["id"] === String(params["id"]));
    const [gone] = index >= 0 ? storedFiles.splice(index, 1) : [storedFiles[0]];
    return HttpResponse.json({ id: gone!["id"], deleted: true, name: gone!["name"] });
  }),
  http.post("/platform/api/files/folders", async ({ request }) => {
    const body = (await request.json()) as Record<string, unknown>;
    const created = {
      id: `folder-${fileFolders.length + 1}`,
      name: String(body["name"]),
      path: `/${String(body["name"])}`,
      parent_id: (body["parent_id"] as string | null) ?? null,
      depth: 0, color: null, is_shared: false, file_count: 0, total_bytes: 0, owner: "",
    };
    fileFolders.push(created);
    return HttpResponse.json(created, { status: 201 });
  }),
];
