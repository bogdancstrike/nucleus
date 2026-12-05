/** Mocked API: groups, members and grants. */

import { http, HttpResponse } from "msw";
import { group, GROUP_KINDS, GROUP_MEMBERS, groupRows, groupsCanGrants, groupsCanMembers } from "../../fixtures/groupsAndOrgs";
import { echo } from "../../fixtures/session";

export const groupHandlers = [
  http.get("/platform/admin/groups/catalogue", ({ request }) =>
    echo(request, {
      fields: [
        { name: "name", label: "Name", kind: "text" },
        { name: "kind", label: "Kind", kind: "enum" },
      ],
      default_columns: ["name", "kind", "permissions", "members"],
      kinds: GROUP_KINDS.map((key) => ({
        key,
        count: groupRows.filter((row) => row["kind"] === key).length,
      })),
      // A slice of the real catalogue, enough to prove the editor renders from
      // it rather than from a list of its own.
      permissions: [
        { code: "audit.view", label: "View the audit log" },
        { code: "records.export", label: "Export records" },
        { code: "records.import", label: "Import records" },
        { code: "logs.view", label: "View system logs" },
        { code: "jobs.manage", label: "Retry and cancel jobs" },
        { code: "health.view", label: "View system health" },
        { code: "roles.manage", label: "Manage roles and permissions" },
      ],
      total: groupRows.length,
      can_manage_members: groupsCanMembers,
      can_manage_grants: groupsCanGrants,
    }),
  ),
  http.put("/platform/admin/groups/:id/members", async ({ params, request }) => {
    if (!groupsCanMembers) {
      return HttpResponse.json({ message: "forbidden" }, { status: 403 });
    }
    const row = groupRows.find((item) => item["id"] === String(params["id"]));
    if (!row) return HttpResponse.json({ message: "not found" }, { status: 404 });
    const body = (await request.json()) as Record<string, unknown>;
    const ids = Array.isArray(body["user_ids"]) ? (body["user_ids"] as string[]) : [];
    const before = (GROUP_MEMBERS[String(params["id"])] ?? []).map((p) => String(p["id"]));
    GROUP_MEMBERS[String(params["id"])] = ids.map((id) => ({
      id, full_name: `Person ${id}`, initials: "PP", email: `${id}@nucleus.local`,
      username: id, avatar_url: null, status: "ACTIVE", role_code: "VIEWER",
      job_title: null,
    }));
    row["member_count"] = ids.length;
    return echo(request, {
      ...row,
      added: ids.filter((id) => !before.includes(id)).length,
      removed: before.filter((id) => !ids.includes(id)).length,
    });
  }),
  http.put("/platform/admin/groups/:id/grants", async ({ params, request }) => {
    // The privilege the page must respect, enforced here so a page that drew
    // the editor without it fails in the component test.
    if (!groupsCanGrants) {
      return HttpResponse.json({ message: "forbidden" }, { status: 403 });
    }
    const row = groupRows.find((item) => item["id"] === String(params["id"]));
    if (!row) return HttpResponse.json({ message: "not found" }, { status: 404 });
    const body = (await request.json()) as Record<string, unknown>;
    const wanted = Array.isArray(body["permissions"])
      ? [...new Set(body["permissions"] as string[])].sort()
      : [];
    const before = (row["permissions"] as string[]) ?? [];
    row["permissions"] = wanted;
    return echo(request, {
      ...row,
      added: wanted.filter((code) => !before.includes(code)),
      removed: before.filter((code) => !wanted.includes(code)),
    });
  }),
  http.get("/platform/admin/groups/:id", ({ params, request }) => {
    const row = groupRows.find((item) => item["id"] === String(params["id"]));
    if (!row) return HttpResponse.json({ message: "not found" }, { status: 404 });
    const members = GROUP_MEMBERS[String(params["id"])] ?? [];
    return echo(request, { ...row, members, member_overflow: 0 });
  }),
  http.put("/platform/admin/groups/:id", async ({ params, request }) => {
    const row = groupRows.find((item) => item["id"] === String(params["id"]));
    if (!row) return HttpResponse.json({ message: "not found" }, { status: 404 });
    const body = (await request.json()) as Record<string, unknown>;
    if ("permissions" in body) {
      return HttpResponse.json(
        {
          error: "validation_error",
          message: "What a group grants is changed on its own, and needs `roles.manage`.",
        },
        { status: 400 },
      );
    }
    Object.assign(row, body);
    return echo(request, row);
  }),
  http.delete("/platform/admin/groups/:id", ({ params, request }) => {
    const index = groupRows.findIndex((item) => item["id"] === String(params["id"]));
    if (index < 0) return HttpResponse.json({ message: "not found" }, { status: 404 });
    const [row] = groupRows.splice(index, 1);
    return echo(request, {
      deleted: true,
      name: String(row!["name"]),
      members_affected: Number(row!["member_count"]),
      permissions_withdrawn: (row!["permissions"] as string[]) ?? [],
    });
  }),
  http.get("/platform/admin/groups", ({ request }) => {
    const url = new URL(request.url);
    const term = (url.searchParams.get("q") ?? "").toLowerCase();
    const wantedKind = url.searchParams.get("kind") ?? "";
    const matched = groupRows.filter((row) => {
      if (wantedKind && String(row["kind"]) !== wantedKind) return false;
      if (term) {
        const haystack = [row["name"], row["description"], row["slug"]]
          .map((value) => (typeof value === "string" ? value.toLowerCase() : ""))
          .join(" ");
        if (!haystack.includes(term)) return false;
      }
      return true;
    });
    return echo(request, {
      items: matched,
      total: matched.length,
      page: 1,
      page_size: 100,
      pages: 1,
      sort: "name",
      order: "asc",
      facets: {
        kind: GROUP_KINDS.map((value) => ({
          value,
          count: groupRows.filter((row) => row["kind"] === value).length,
        })),
      },
      columns: ["name", "kind", "permissions", "members"],
      can_manage_members: groupsCanMembers,
      can_manage_grants: groupsCanGrants,
    });
  }),
  http.post("/platform/admin/groups", async ({ request }) => {
    if (!groupsCanMembers) {
      return HttpResponse.json({ message: "forbidden" }, { status: 403 });
    }
    const body = (await request.json()) as Record<string, unknown>;
    const name = typeof body["name"] === "string" ? body["name"] : "";
    const slug = name.toLowerCase().replace(/[^a-z0-9]+/g, "-").replace(/^-|-$/g, "");
    const row = group({
      id: `grp-${slug}`,
      name,
      slug,
      kind: typeof body["kind"] === "string" ? body["kind"] : "TEAM",
      description: typeof body["description"] === "string" ? body["description"] : null,
      // Never on creation, whatever was sent — the same rule the service has.
      permissions: [],
    });
    groupRows.push(row);
    GROUP_MEMBERS[String(row["id"])] = [];
    return HttpResponse.json(row, { status: 201 });
  }),
];
