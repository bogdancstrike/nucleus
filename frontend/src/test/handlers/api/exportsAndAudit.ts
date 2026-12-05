/** Mocked API: exports and the audit log. */

import { CORRELATION_HEADER } from "@/config";
import { http, HttpResponse } from "msw";
import { exportCatalogue, exportDatasets, exportOf, exportRows, exportSizes } from "../../fixtures/exports";
import { auditCatalogue, auditEntry, auditPage, auditRows } from "../../fixtures/notificationsAndAudit";
import { echo } from "../../fixtures/session";

export const exportAuditHandlers = [
  // ── Exports (§30) ─────────────────────────────────────────────────────
  // `catalogue` and `estimate` before the `:id` rule, for the reason the audit
  // export is: MSW matches segments loosely, so `:id` would swallow both.
  http.get("/platform/exports/catalogue", ({ request }) => echo(request, exportCatalogue())),
  http.post("/platform/exports/estimate", async ({ request }) => {
    const body = (await request.json()) as { resource_type?: string; format?: string };
    const dataset = String(body.resource_type ?? "ticket");
    const format = String(body.format ?? "csv");
    const rows = exportSizes[dataset] ?? 0;
    const ceiling = format === "xlsx" ? 20_000 : 100_000;
    return HttpResponse.json({
      resource_type: dataset,
      format,
      description: exportDatasets.find((entry) => entry.key === dataset)?.label ?? dataset,
      columns: exportDatasets.find((entry) => entry.key === dataset)?.columns ?? [],
      rows,
      maximum: ceiling,
      streams_up_to: 50_000,
      // Derived from the counts, not asserted: the whole point of `estimate`
      // is that these two follow from the number of rows.
      can_stream: rows <= (format === "xlsx" ? 20_000 : 50_000),
      can_queue: rows <= ceiling,
      too_large: rows > ceiling,
    });
  }),
  http.post("/platform/exports/:id/again", ({ params }) => {
    const source = exportRows.find((row) => row["id"] === params["id"]);
    const made = exportOf({
      ...source,
      id: `again-${String(params["id"])}`,
      reference: "EXP-000199",
      status: "QUEUED",
      rows: null,
      size_bytes: null,
      progress: 0,
      stalled: false,
      expired: false,
      finished_at: null,
    });
    exportRows.unshift(made);
    return HttpResponse.json(made, { status: 201 });
  }),
  http.get("/platform/exports/:id/download", ({ params }) => {
    const row = exportRows.find((item) => item["id"] === params["id"]);
    if (!row || !row["downloadable"]) {
      return HttpResponse.json(
        { error: "conflict", message: "That export has no file.", details: {} },
        { status: 409 },
      );
    }
    return HttpResponse.json({
      url: "https://storage.example/exports/EXP-000101.csv?signature=x",
      method: "GET",
      expires_in: 900,
      filename: "ticket-2026-09-08-0901.csv",
      content_type: "text/csv; charset=utf-8",
      size_bytes: row["size_bytes"],
      rows: row["rows"],
    });
  }),
  http.get("/platform/exports/:id", ({ request, params }) => {
    const row = exportRows.find((item) => item["id"] === params["id"]);
    return row
      ? echo(request, row)
      : HttpResponse.json(
          { error: "not_found", message: "That export does not exist.", details: {} },
          { status: 404 },
        );
  }),
  // Two presses, as the endpoint has: the file on the first, the record on the
  // second, and `removed` says which happened.
  http.delete("/platform/exports/:id", ({ params }) => {
    const index = exportRows.findIndex((item) => item["id"] === params["id"]);
    if (index < 0) {
      return HttpResponse.json(
        { error: "not_found", message: "That export does not exist.", details: {} },
        { status: 404 },
      );
    }
    const row = exportRows[index]!;
    if (!row["has_file"]) {
      exportRows.splice(index, 1);
      return HttpResponse.json({ ...row, removed: true });
    }
    // `rows` and `size_bytes` stay, as the server keeps them: the record is
    // what was exported, and the file going does not unmake that.
    const dropped = exportOf({ ...row, has_file: false });
    exportRows[index] = dropped;
    return HttpResponse.json({ ...dropped, removed: false });
  }),
  http.post("/platform/exports", async ({ request }) => {
    const body = (await request.json()) as { resource_type?: string; format?: string };
    const dataset = String(body.resource_type ?? "ticket");
    const made = exportOf({
      id: "exp-new",
      reference: "EXP-000200",
      name: `${dataset} — ${String(body.format ?? "csv").toUpperCase()}`,
      status: "QUEUED",
      resource_type: dataset,
      format: String(body.format ?? "csv"),
      description: exportDatasets.find((entry) => entry.key === dataset)?.label ?? dataset,
      ran_as: "greenlet",
    });
    exportRows.unshift(made);
    return HttpResponse.json(made, { status: 201 });
  }),
  http.get("/platform/exports", ({ request }) => {
    const query = new URL(request.url).searchParams;
    const status = query.get("status") ?? "";
    const items = exportRows.filter((row) => !status || row["status"] === status);
    return echo(request, {
      items,
      total: items.length,
      page: 1,
      page_size: 50,
      pages: 1,
      facets: {},
      columns: ["reference", "name", "status", "rows", "created_at"],
    });
  }),
  http.get("/platform/admin/audit/catalog", ({ request }) => echo(request, auditCatalogue)),
  // Before the `:id` rule: MSW matches path segments loosely, so `:id`
  // would swallow "export". Flask's typed <uuid:> converter would not.
  http.get("/platform/admin/audit/export", ({ request }) =>
    HttpResponse.text("\ufeffWhen,Actor\n2026-09-03T11:00:00Z,Mara Manager\n", {
      headers: {
        "Content-Type": "text/csv; charset=utf-8",
        "Content-Disposition": 'attachment; filename="audit-log-2026-09-03-1200.csv"',
        [CORRELATION_HEADER]: request.headers.get(CORRELATION_HEADER) ?? "",
      },
    }),
  ),
  http.get("/platform/admin/audit/:id", ({ request }) => echo(request, auditEntry)),
  http.get("/platform/admin/audit", ({ request }) => {
    // Honours the filters the page sends, so a test asserting "one row after
    // filtering" asserts the request rather than a conveniently short fixture.
    const query = new URL(request.url).searchParams;
    const actions = query.get("action")?.split(",").filter(Boolean) ?? [];
    const items = auditRows.filter((row) => !actions.length || actions.includes(row.action));
    return echo(request, auditPage(items));
  }),
  http.post("/platform/api/explorer/export", ({ request }) =>
    HttpResponse.text("\ufeffReference,Title\nTSK-001,Review\n", {
      headers: {
        "Content-Type": "text/csv; charset=utf-8",
        "Content-Disposition": 'attachment; filename="task-2026-09-03-1200.csv"',
        [CORRELATION_HEADER]: request.headers.get(CORRELATION_HEADER) ?? "",
      },
    }),
  ),
  http.get("/platform/api/audit/timeline", ({ request }) => {
    const query = new URL(request.url).searchParams;
    const resourceType = query.get("resource_type") ?? "";
    const resourceId = query.get("resource_id") ?? "";
    // The thread, as the service builds it: the record's own entries plus the
    // ones belonging to the records it is joined to (§48).
    const thread = query.get("thread") === "true";
    const neighbour = {
      ...auditEntry,
      id: "audit-neighbour",
      resource_type: "customer",
      resource_id: "customer-1",
      resource_label: "Lakeside Group",
      message: "the account was edited",
    };
    return echo(request, {
      items: thread ? [auditEntry, neighbour] : [auditEntry],
      total: thread ? 2 : 1,
      resource_type: resourceType,
      resource_id: resourceId,
      limit: Number(query.get("limit") ?? 50),
      thread,
      subjects: thread
        ? [
            { resource_type: resourceType, resource_id: resourceId, label: "" },
            { resource_type: "customer", resource_id: "customer-1", label: "Lakeside Group" },
          ]
        : [{ resource_type: resourceType, resource_id: resourceId, label: "" }],
    });
  }),
];
