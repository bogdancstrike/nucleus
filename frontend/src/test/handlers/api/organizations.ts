/** Mocked API: organisations, departments and teams. */

import { http, HttpResponse } from "msw";
import { ORG_TREES, orgRows, orgsCanManage } from "../../fixtures/groupsAndOrgs";
import { echo, text } from "../../fixtures/session";

export const organizationHandlers = [
  http.get("/platform/admin/organizations/catalogue", ({ request }) =>
    echo(request, {
      fields: [{ name: "name", label: "Name", kind: "text" }],
      default_columns: ["name", "tier", "industry", "country", "people"],
      tiers: ["TRIAL", "STARTER", "STANDARD", "ENTERPRISE"],
      statuses: ["ACTIVE", "SUSPENDED", "ARCHIVED"],
      regions: [
        { id: "reg-emea", name: "EMEA", code: "EMEA", timezone: "Europe/Amsterdam", currency: "EUR" },
        { id: "reg-amer", name: "Americas", code: "AMER", timezone: "America/New_York", currency: "USD" },
      ],
      max_depth: 4,
      total: orgRows.length,
      can_manage: orgsCanManage,
      // The reader's own tenant, so the page opens on theirs rather than on
      // whichever sorted first.
      own_organization_id: "org-northwind",
      industries: ["Logistics"],
    }),
  ),
  http.post("/platform/admin/organizations/:id/departments", async ({ params, request }) => {
    if (!orgsCanManage) return HttpResponse.json({ message: "forbidden" }, { status: 403 });
    const shape = ORG_TREES[String(params["id"])];
    if (!shape) return HttpResponse.json({ message: "not found" }, { status: 404 });
    const body = (await request.json()) as Record<string, unknown>;
    const code = text(body["code"]).toUpperCase();
    const node = {
      id: `dep-${code}`, name: text(body["name"]), code,
      description: null, cost_center: null,
      parent_id: (body["parent_id"] as string | null) ?? null,
      manager: null, depth: 0, people: 0, people_in_subtree: 0,
      teams: [], children: [],
    };
    const parentId = node.parent_id;
    if (parentId) {
      const attach = (list: Array<Record<string, unknown>>): boolean => {
        for (const item of list) {
          if (item["id"] === parentId) {
            node.depth = Number(item["depth"]) + 1;
            (item["children"] as Array<unknown>).push(node);
            return true;
          }
          if (attach(item["children"] as Array<Record<string, unknown>>)) return true;
        }
        return false;
      };
      attach(shape["departments"] as Array<Record<string, unknown>>);
    } else {
      (shape["departments"] as Array<unknown>).push(node);
    }
    return HttpResponse.json(node, { status: 201 });
  }),
  http.put("/platform/admin/departments/:id", async ({ params, request }) => {
    if (!orgsCanManage) return HttpResponse.json({ message: "forbidden" }, { status: 403 });
    const body = (await request.json()) as Record<string, unknown>;
    const id = String(params["id"]);
    // The cycle the server refuses, refused here too — a fixture that allowed
    // it would let the page ship a control that corrupts the tree.
    let found: Record<string, unknown> | null = null;
    const find = (list: Array<Record<string, unknown>>): void => {
      for (const item of list) {
        if (item["id"] === id) found = item;
        find(item["children"] as Array<Record<string, unknown>>);
      }
    };
    for (const shape of Object.values(ORG_TREES)) {
      find(shape["departments"] as Array<Record<string, unknown>>);
    }
    if (!found) return HttpResponse.json({ message: "not found" }, { status: 404 });
    if (body["parent_id"] === id) {
      return HttpResponse.json(
        { error: "conflict", message: "It cannot sit inside itself." },
        { status: 409 },
      );
    }
    const node = found as Record<string, unknown>;
    return echo(request, {
      id,
      name: String(node["name"]),
      code: String(node["code"]),
      parent_id: (body["parent_id"] as string | null) ?? null,
    });
  }),
  http.delete("/platform/admin/departments/:id", ({ params, request }) => {
    if (!orgsCanManage) return HttpResponse.json({ message: "forbidden" }, { status: 403 });
    const id = String(params["id"]);
    // `dep-eng` has people, teams and children: the refusal the page must
    // relay rather than swallow.
    if (id === "dep-eng") {
      return HttpResponse.json(
        {
          error: "conflict",
          message: "Engineering still has 2 people, 1 team, 1 sub-department. Move them first.",
        },
        { status: 409 },
      );
    }
    for (const shape of Object.values(ORG_TREES)) {
      const prune = (list: Array<Record<string, unknown>>): void => {
        const index = list.findIndex((item) => item["id"] === id);
        if (index >= 0) {
          list.splice(index, 1);
          return;
        }
        for (const item of list) prune(item["children"] as Array<Record<string, unknown>>);
      };
      prune(shape["departments"] as Array<Record<string, unknown>>);
    }
    return echo(request, { deleted: true, name: "Retired department" });
  }),
  http.get("/platform/admin/organizations/:id", ({ params, request }) => {
    const row = orgRows.find((item) => item["id"] === String(params["id"]));
    const shape = ORG_TREES[String(params["id"])];
    if (!row || !shape) return HttpResponse.json({ message: "not found" }, { status: 404 });
    return echo(request, {
      organization: orgsCanManage ? { ...row, annual_revenue: 12_400_000 } : row,
      ...shape,
      max_depth: 4,
      can_manage: orgsCanManage,
    });
  }),
  http.put("/platform/admin/organizations/:id", async ({ params, request }) => {
    if (!orgsCanManage) return HttpResponse.json({ message: "forbidden" }, { status: 403 });
    const row = orgRows.find((item) => item["id"] === String(params["id"]));
    if (!row) return HttpResponse.json({ message: "not found" }, { status: 404 });
    Object.assign(row, (await request.json()) as Record<string, unknown>);
    return echo(request, row);
  }),
  http.get("/platform/admin/organizations", ({ request }) =>
    echo(request, {
      // `annual_revenue` present only for a reader who may manage — mirroring
      // the service, so the page's guard is exercised rather than assumed.
      items: orgRows.map((row) =>
        orgsCanManage ? { ...row, annual_revenue: 12_400_000 } : row,
      ),
      total: orgRows.length,
      page: 1,
      page_size: 100,
      pages: 1,
      sort: "name",
      order: "asc",
      facets: {
        tier: [...new Set(orgRows.map((row) => String(row["tier"])))].map((value) => ({
          value,
          count: orgRows.filter((row) => row["tier"] === value).length,
        })),
      },
      columns: ["name", "tier", "industry", "country", "people"],
      can_manage: orgsCanManage,
    }),
  ),
];
