/** Mocked API: dashboards, maps, the directory and saved reports. */

import { http, HttpResponse } from "msw";
import { analysisCatalogue, analysisResult, savedReports } from "../../fixtures/analysisAndReports";
import { DASHBOARD_KINDS, dashboardById, savedDashboards } from "../../fixtures/dashboardsAndFiles";
import { explorerCatalogue } from "../../fixtures/explorerCatalogue";
import { mapCatalogue, mapPlaces, people } from "../../fixtures/peopleAndMaps";
import { echo } from "../../fixtures/session";

export const dashboardReportHandlers = [
  http.get("/platform/api/dashboards", ({ request }) =>
    echo(request, {
      items: savedDashboards.map(({ widgets: _widgets, ...rest }) => rest),
      total: savedDashboards.length,
      widget_kinds: DASHBOARD_KINDS,
      columns: 12,
      datasets: explorerCatalogue.items.map((item) => ({
        key: item.key, label: item.label, path: item.path,
      })),
      can_create: true,
      can_share: true,
    }),
  ),
  http.post("/platform/api/dashboards", async ({ request }) => {
    const body = (await request.json()) as Record<string, unknown>;
    // Widgets arrive *with* the dashboard, laid out left to right — the fixture
    // does what the server does, so a wizard that forgot to send them fails.
    const asked = (body["widgets"] as { kind: string; title?: string }[] | undefined) ?? [];
    const widgets = asked.map((entry, index) => ({
      id: `widget-new-${index}`,
      kind: entry.kind,
      title: entry.title ?? entry.kind,
      subtitle: null,
      x: (index * 3) % 12,
      y: Math.floor((index * 3) / 12),
      width: 3,
      height: 2,
      position: index,
      config: {},
    }));
    const created = {
      ...dashboardById("dash-1"),
      ...body,
      id: `dash-${savedDashboards.length + 1}`,
      widgets,
      widget_count: widgets.length,
      widget_kinds: [...new Set(widgets.map((widget) => widget.kind))].sort(),
      is_home: false,
      can_edit: true,
    };
    savedDashboards.push(created);
    return HttpResponse.json(created, { status: 201 });
  }),
  http.get("/platform/api/dashboards/:id", ({ request, params }) =>
    echo(request, dashboardById(String(params["id"]))),
  ),
  http.put("/platform/api/dashboards/:id", async ({ request, params }) => {
    const body = (await request.json()) as Record<string, unknown>;
    const found = dashboardById(String(params["id"]));
    // One home per person, as the server enforces it — a fixture that let two
    // stand would hide the bug the assertion is looking for.
    if (body["is_home"]) {
      for (const item of savedDashboards) item["is_home"] = item["id"] === found["id"];
    }
    Object.assign(found, body);
    return HttpResponse.json(found);
  }),
  http.delete("/platform/api/dashboards/:id", ({ params }) => {
    const index = savedDashboards.findIndex((item) => item["id"] === String(params["id"]));
    const [gone] = index >= 0 ? savedDashboards.splice(index, 1) : [dashboardById("dash-1")];
    return HttpResponse.json({ id: gone!["id"], deleted: true, name: gone!["name"] });
  }),
  http.post("/platform/api/dashboards/:id/widgets", async ({ request, params }) => {
    const body = (await request.json()) as Record<string, unknown>;
    const found = dashboardById(String(params["id"]));
    const widgets = found["widgets"] as Record<string, unknown>[];
    // Under the others, as the service places a widget nobody dropped — a
    // fixture that stacked them all at (0, 0) would hide the rearrangement
    // that made the server place them at all.
    const bottom = widgets.reduce(
      (lowest, widget) => Math.max(lowest, Number(widget["y"]) + Number(widget["height"])),
      0,
    );
    widgets.push({
      id: `widget-${widgets.length + 1}`,
      subtitle: null,
      x: 0, y: bottom, width: 6, height: 2,
      position: widgets.length,
      config: {},
      ...body,
    });
    found["widget_count"] = widgets.length;
    found["widget_kinds"] = [...new Set(widgets.map((widget) => widget["kind"]))];
    return HttpResponse.json(found, { status: 201 });
  }),
  http.put("/platform/api/dashboards/:id/widgets/:widgetId", async ({ request, params }) => {
    const body = (await request.json()) as Record<string, unknown>;
    const found = dashboardById(String(params["id"]));
    const widgets = found["widgets"] as Record<string, unknown>[];
    const widget = widgets.find((item) => item["id"] === String(params["widgetId"]));
    if (widget) Object.assign(widget, body);
    return HttpResponse.json(found);
  }),
  http.delete("/platform/api/dashboards/:id/widgets/:widgetId", ({ params }) => {
    const found = dashboardById(String(params["id"]));
    const widgets = found["widgets"] as Record<string, unknown>[];
    const index = widgets.findIndex((item) => item["id"] === String(params["widgetId"]));
    if (index >= 0) widgets.splice(index, 1);
    found["widget_count"] = widgets.length;
    return HttpResponse.json(found);
  }),
  http.put("/platform/api/dashboards/:id/arrange", async ({ request, params }) => {
    const body = (await request.json()) as { widgets: Record<string, unknown>[] };
    const found = dashboardById(String(params["id"]));
    const widgets = found["widgets"] as Record<string, unknown>[];
    // Reordered *and* repositioned, because one drag produces both and a
    // fixture that only stored the geometry would let the order silently drop.
    found["widgets"] = body.widgets.map((placement, position) => ({
      ...widgets.find((item) => item["id"] === placement["id"]),
      ...placement,
      position,
    }));
    return HttpResponse.json(found);
  }),
  http.get("/platform/api/maps/catalog", ({ request }) => echo(request, mapCatalogue)),
  http.get("/platform/api/maps/places", ({ request }) => {
    const url = new URL(request.url);
    return echo(request, mapPlaces(url.searchParams.get("dataset") ?? "customer"));
  }),
  // Every "pick a person" control reads this — the assignee on a task, the
  // owner on a project, the members of a share. Filtered here the way the
  // server filters it, so a test can type a name and assert what came back
  // rather than only that a box exists.
  http.get("/platform/api/directory/people", ({ request }) => {
    const term = new URL(request.url).searchParams.get("q")?.toLowerCase() ?? "";
    const items = people.filter(
      (person) => !term || person.name.toLowerCase().includes(term),
    );
    return echo(request, { items, total: items.length, page: 1, page_size: 25, pages: 1 });
  }),
  http.get("/platform/api/analysis/catalog", ({ request }) => echo(request, analysisCatalogue)),
  http.get("/platform/api/reports", ({ request }) =>
    echo(request, {
      items: savedReports,
      total: savedReports.length,
      visualizations: ["bar", "hbar", "line", "area", "pie", "stacked-bar", "treemap", "table"],
      can_create: true,
      can_share: true,
    }),
  ),
  http.post("/platform/api/reports", async ({ request }) => {
    const body = (await request.json()) as Record<string, unknown>;
    const created = {
      ...savedReports[0],
      ...body,
      id: `report-${savedReports.length + 1}`,
      owner: { id: "user-1", name: "Ada Administrator", email: "admin@nucleus.example" },
      can_edit: true,
      members: [],
      run_count: 0,
      last_run_at: null,
    };
    savedReports.push(created);
    return HttpResponse.json(created, { status: 201 });
  }),
  http.post("/platform/api/reports/:id/run", async ({ params, request }) => {
    const report = savedReports.find((item) => item["id"] === params["id"]) ?? savedReports[0]!;
    const overrides = (await request.json().catch(() => ({}))) as { period?: string };
    return HttpResponse.json({
      report,
      result: analysisResult({
        resource_type: String(report["resource_type"]),
        dimensions: report["dimensions"] as { field: string }[],
        measures: report["metrics"] as { aggregation: string; field?: string }[],
        period: overrides.period ?? String(report["period"]),
      }),
    });
  }),
  http.post("/platform/api/reports/:id/duplicate", ({ params }) => {
    const source = savedReports.find((item) => item["id"] === params["id"]) ?? savedReports[0]!;
    const copy = {
      ...source,
      id: `${String(source["id"])}-copy`,
      name: `${String(source["name"])} (copy)`,
      scope: "PRIVATE",
      can_edit: true,
    };
    savedReports.push(copy);
    return HttpResponse.json(copy, { status: 201 });
  }),
  http.get("/platform/api/reports/:id", ({ request, params }) =>
    echo(request, savedReports.find((item) => item["id"] === params["id"]) ?? savedReports[0]!),
  ),
  http.put("/platform/api/reports/:id", async ({ request, params }) => {
    const body = (await request.json()) as Record<string, unknown>;
    const index = savedReports.findIndex((item) => item["id"] === params["id"]);
    const updated = { ...savedReports[Math.max(index, 0)], ...body };
    if (index >= 0) savedReports[index] = updated;
    return HttpResponse.json(updated);
  }),
  http.delete("/platform/api/reports/:id", ({ params }) => {
    const index = savedReports.findIndex((item) => item["id"] === params["id"]);
    if (index >= 0) savedReports.splice(index, 1);
    return HttpResponse.json({ deleted: true, id: params["id"] });
  }),
];
