/** Mocked API: report documents, analysis, explorer queries, bulk changes and insights. */

import { CORRELATION_HEADER } from "@/config";
import { asText } from "@/lib/text";
import { http, HttpResponse } from "msw";
import { analysisResult } from "../../fixtures/analysisAndReports";
import { documentPage, documentShape, renderedDocuments, savedDocuments } from "../../fixtures/documentsAndComments";
import { entityRows, explorerCatalogue } from "../../fixtures/explorerCatalogue";
import { entityInsights, entityResult, explorerResult } from "../../fixtures/explorerResults";
import { echo } from "../../fixtures/session";

export const documentBulkHandlers = [
  // ── report documents (§28) ────────────────────────────────────────────
  // A composed page, exported as PDF or DOCX. A store the handlers mutate,
  // for the same reason the reports one is: a builder test that could not read
  // back what it saved would be asserting the request rather than the result.
  http.get("/platform/api/report-documents", ({ request }) =>
    echo(request, {
      items: savedDocuments,
      total: savedDocuments.length,
      block_kinds: [
        "CHART", "DIVIDER", "HEADING", "METRICS", "PAGE_BREAK", "REPORT", "SPACER",
        "TABLE", "TEXT",
      ],
      formats: ["docx", "pdf"],
      page_sizes: ["A4", "LETTER"],
      defaults: documentPage(),
      datasets: [
        { key: "order", label: "Orders", path: "/orders" },
        { key: "ticket", label: "Tickets", path: "/tickets" },
      ],
      can_create: true,
      can_share: true,
    }),
  ),
  http.post("/platform/api/report-documents", async ({ request }) => {
    const body = (await request.json()) as Record<string, unknown>;
    const created = {
      ...documentShape(
        `doc-${savedDocuments.length + 1}`,
        typeof body["name"] === "string" ? body["name"] : "Untitled",
      ),
      ...body,
      page: { ...documentPage(), ...((body["page"] as object) ?? {}) },
    };
    savedDocuments.push(created);
    return HttpResponse.json(created, { status: 201 });
  }),
  http.get("/platform/api/report-documents/:id", ({ request, params }) =>
    echo(
      request,
      savedDocuments.find((item) => item["id"] === params["id"]) ?? savedDocuments[0]!,
    ),
  ),
  http.put("/platform/api/report-documents/:id", async ({ request, params }) => {
    const body = (await request.json()) as Record<string, unknown>;
    const index = savedDocuments.findIndex((item) => item["id"] === params["id"]);
    const updated = {
      ...savedDocuments[Math.max(index, 0)],
      ...body,
      // The server answers with a fresh `updated_at`, and the builder reloads
      // its draft from it — so a stub that kept the old one would leave the
      // page showing what it sent rather than what came back.
      updated_at: new Date().toISOString(),
    };
    if (index >= 0) savedDocuments[index] = updated;
    return HttpResponse.json(updated);
  }),
  http.post("/platform/api/report-documents/compose", async ({ request }) => {
    // Shaped like the service's own composition — a cover, the numbers, a
    // chart per grouping, the newest rows — so a test asserting "this is a
    // draft somebody can edit" is asserting the real answer's shape.
    const body = (await request.json()) as { entity?: string; period?: string };
    const entity = body.entity ?? "order";
    const composed = {
      ...documentShape(`doc-${savedDocuments.length + 1}`, `Orders report`),
      blocks: [
        { id: "b1", kind: "HEADING", text: "Orders", level: 1 },
        { id: "b2", kind: "TEXT", text: "Composed from what this dataset declares." },
        { id: "b3", kind: "METRICS", entity, caption: "By the numbers", filters: {} },
        {
          id: "b4",
          kind: "CHART",
          entity,
          dimension: "channel",
          chart: "bar",
          aggregation: "count",
          show: "chart",
          caption: "Orders by channel",
          filters: {},
        },
        { id: "b5", kind: "PAGE_BREAK" },
        { id: "b6", kind: "TABLE", entity, order: "desc", limit: 20, filters: {} },
      ],
    };
    savedDocuments.push(composed);
    return HttpResponse.json(composed, { status: 201 });
  }),
  http.post("/platform/api/report-documents/:id/duplicate", ({ params }) => {
    const source =
      savedDocuments.find((item) => item["id"] === params["id"]) ?? savedDocuments[0]!;
    const copy = {
      ...source,
      id: `${String(source["id"])}-copy`,
      name: `${String(source["name"])} (2)`,
      scope: "PRIVATE",
      can_edit: true,
    };
    savedDocuments.push(copy);
    return HttpResponse.json(copy, { status: 201 });
  }),
  http.post("/platform/api/report-documents/:id/render", async ({ request }) => {
    renderedDocuments.push((await request.json()) as Record<string, unknown>);
    // A real PDF is a byte stream, and the download helper reads it as a blob.
    return new HttpResponse(new Blob([new Uint8Array([37, 80, 68, 70])]), {
      headers: {
        "Content-Type": "application/pdf",
        "Content-Disposition": 'attachment; filename="document.pdf"',
      },
    });
  }),
  http.delete("/platform/api/report-documents/:id", ({ params }) => {
    const index = savedDocuments.findIndex((item) => item["id"] === params["id"]);
    if (index >= 0) savedDocuments.splice(index, 1);
    return HttpResponse.json({ deleted: true, id: params["id"], name: "gone" });
  }),
  http.post("/platform/api/analysis/run", async ({ request }) =>
    HttpResponse.json(analysisResult((await request.json()) as Parameters<typeof analysisResult>[0]), {
      headers: { [CORRELATION_HEADER]: request.headers.get(CORRELATION_HEADER) ?? "" },
    }),
  ),
  http.post("/platform/api/explorer/query", async ({ request }) => {
    const body = (await request.json()) as {
      resource_type?: string;
      filters?: Record<string, unknown>;
      columns?: string[];
    };
    // The Data Explorer's own tests assert against `explorerResult`; the
    // entity pages ask for five other datasets, and a handler that answered
    // "task" to all of them would let a page draw the wrong entity and pass.
    // A per-lane query is answered by `entityResult` even for tasks, because a
    // handler that ignored the status filter would put the same card in every
    // lane of the board and the board would still look right.
    const scoped = Boolean((body as { filters?: Record<string, unknown> }).filters?.["status"]);
    return echo(request, body.resource_type !== "task" || scoped
      ? entityResult(body)
      : explorerResult);
  }),
  // ── bulk (§43, §75) ──────────────────────────────────────────────────
  //
  // The preview answers from the selection it is *sent*, so a test that ticks
  // two rows sees two and a test that selects a filter sees the fixture's
  // total. A handler returning a constant would let the page draw a number it
  // never asked for and pass.
  http.post("/platform/api/records/:resourceType/bulk/preview", async ({ params, request }) => {
    const body = (await request.json()) as {
      action?: string;
      changes?: Record<string, unknown>;
      selection?: { ids?: string[]; query?: { resource_type?: string }; excluded?: string[] };
    };
    const key = String(params["resourceType"]);
    const resource = explorerCatalogue.items.find((item) => item.key === key);
    const rows = entityRows[key] ?? [];
    const ids = body.selection?.ids ?? [];
    const excluded = new Set(body.selection?.excluded ?? []);
    const matched = body.selection?.query
      ? rows.filter((row) => !excluded.has(String(row["id"])))
      : rows.filter((row) => ids.includes(String(row["id"])));
    const byHand = matched.filter((row) => ids.includes(String(row["id"]))).length;
    return echo(request, {
      resource_type: key,
      action: body.action ?? "update",
      changes: body.changes ?? {},
      total: matched.length,
      by_hand: byHand,
      by_filter: matched.length - byHand,
      limit: 500,
      over_limit: false,
      sample: matched.slice(0, 5).map((row) => ({
        id: String(row["id"]),
        title: asText(row[resource?.title_field ?? "name"] ?? row["reference"] ?? ""),
      })),
      refused: [],
      eligible: matched.length,
      describes: `${matched.length} ${(resource?.label ?? "records").toLowerCase()} you selected`,
    });
  }),
  http.post("/platform/api/records/:resourceType/bulk", async ({ params, request }) => {
    const body = (await request.json()) as {
      action?: string;
      selection?: { ids?: string[]; query?: unknown; excluded?: string[] };
    };
    const key = String(params["resourceType"]);
    const resource = explorerCatalogue.items.find((item) => item.key === key);
    const rows = entityRows[key] ?? [];
    const ids = body.selection?.ids ?? [];
    const excluded = new Set(body.selection?.excluded ?? []);
    const matched = body.selection?.query
      ? rows.filter((row) => !excluded.has(String(row["id"])))
      : rows.filter((row) => ids.includes(String(row["id"])));
    // One refusal, always, when more than one row is selected: the partial
    // outcome is the state this feature exists to report, and a fixture that
    // only ever succeeds would let the result panel ship untested.
    const failed = matched.length > 1
      ? [{
          id: String(matched[matched.length - 1]!["id"]),
          title: asText(matched[matched.length - 1]![resource?.title_field ?? "name"] ?? ""),
          error: "conflict",
          message: "Somebody else changed it while you were looking.",
        }]
      : [];
    const applied = matched.length - failed.length;
    return echo(request, {
      resource_type: key,
      action: body.action ?? "update",
      requested: matched.length,
      applied,
      unchanged: 0,
      failed,
      records: matched.slice(0, 5).map((row) => ({
        id: String(row["id"]),
        title: asText(row[resource?.title_field ?? "name"] ?? ""),
      })),
      message: failed.length
        ? `Updated ${applied} ${(resource?.label ?? "records").toLowerCase()}; ${failed.length} could not be updated.`
        : `Updated ${applied} ${(resource?.label ?? "records").toLowerCase()}.`,
    });
  }),
  http.post("/platform/api/explorer/insights", async ({ request }) => {
    const body = (await request.json()) as { resource_type?: string };
    return echo(request, entityInsights(body.resource_type ?? "task"));
  }),
];
