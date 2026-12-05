/** Mocked API: the import wizard. */

import { http, HttpResponse } from "msw";
import { importCatalogue, importDetail, importOf, importRows, importStaged } from "../../fixtures/imports";
import { echo } from "../../fixtures/session";

export const importHandlers = [
  // ── Import wizard (§29) ───────────────────────────────────────────────
  // `catalogue` before `:id`, for the reason the audit export is: MSW matches
  // path segments loosely, so `:id` would swallow it.
  http.get("/platform/imports/catalogue", ({ request }) => echo(request, importCatalogue)),
  http.put("/platform/imports/:id/mapping", async ({ request, params }) => {
    const body = (await request.json()) as { column_mapping: Record<string, string> };
    const index = importRows.findIndex((item) => item["id"] === params["id"]);
    if (index < 0) {
      return HttpResponse.json(
        { error: "not_found", message: "That import does not exist.", details: {} },
        { status: 404 },
      );
    }
    const mapping = Object.fromEntries(
      Object.entries(body.column_mapping).filter(([, field]) => field),
    );
    // Validation the way the service does it: a mapped `Segment` makes the
    // second row wrong, and a row with nothing in any mapped column is
    // skipped rather than counted either way.
    const staged = (importRows[index]!["staged"] as Record<string, string>[]) ?? [];
    const errors: Array<Record<string, unknown>> = [];
    let skipped = 0;
    staged.forEach((source, position) => {
      const values = Object.keys(mapping).map((column) => source[column] ?? "");
      if (!values.some((value) => value.trim())) {
        skipped += 1;
        return;
      }
      for (const [column, field] of Object.entries(mapping)) {
        if (field === "segment" && source[column] && source[column] !== "SMB") {
          errors.push({
            line: position + 2,
            column,
            field,
            value: source[column],
            message: `${source[column]} is not a segment this record can have.`,
          });
        }
      }
    });
    const invalid = new Set(errors.map((problem) => problem["line"])).size;
    const required = ["name"].filter((name) => !Object.values(mapping).includes(name));
    const updated = importOf({
      ...importRows[index],
      column_mapping: mapping,
      unmapped_required: required,
      total_rows: staged.length,
      skipped_rows: skipped,
      invalid_rows: invalid,
      valid_rows: staged.length - skipped - invalid,
      errors,
      step: "PREVIEW",
      status: staged.length - skipped - invalid > 0 ? "VALIDATED" : "DRAFT",
    });
    importRows[index] = updated;
    return HttpResponse.json(importDetail(updated));
  }),
  http.post("/platform/imports/:id/execute", ({ params }) => {
    const index = importRows.findIndex((item) => item["id"] === params["id"]);
    if (index < 0) {
      return HttpResponse.json(
        { error: "not_found", message: "That import does not exist.", details: {} },
        { status: 404 },
      );
    }
    const row = importRows[index]!;
    if (!row["can_execute"]) {
      return HttpResponse.json(
        {
          error: "conflict",
          message: "That import cannot be run yet.",
          details: { status: row["status"] },
        },
        { status: 409 },
      );
    }
    // All-or-nothing, and finished by the time the answer comes back: the
    // staged file goes, because the rows have become records.
    const done = importOf({
      ...row,
      status: "COMPLETED",
      step: "DONE",
      imported_rows: row["valid_rows"],
      completed_at: "2026-09-08T09:10:00Z",
      staged: [],
    });
    importRows[index] = done;
    return HttpResponse.json(importDetail(done), { status: 202 });
  }),
  http.get("/platform/imports/:id/problems", () =>
    HttpResponse.text(
      "\ufeffLine,Column,Value,Problem\n3,Segment,NOT-A-SEGMENT,not a segment\n",
      {
        headers: {
          "Content-Type": "text/csv; charset=utf-8",
          "Content-Disposition": 'attachment; filename="IMP-000202-problems.csv"',
        },
      },
    ),
  ),
  http.get("/platform/imports/:id", ({ request, params }) => {
    const row = importRows.find((item) => item["id"] === params["id"]);
    return row
      ? echo(request, importDetail(row))
      : HttpResponse.json(
          { error: "not_found", message: "That import does not exist.", details: {} },
          { status: 404 },
        );
  }),
  // Two presses, as the endpoint has: the staged file on the first, the record
  // on the second, and `removed` says which happened.
  http.delete("/platform/imports/:id", ({ params }) => {
    const index = importRows.findIndex((item) => item["id"] === params["id"]);
    if (index < 0) {
      return HttpResponse.json(
        { error: "not_found", message: "That import does not exist.", details: {} },
        { status: 404 },
      );
    }
    const row = importRows[index]!;
    if (!["DRAFT", "VALIDATED"].includes(String(row["status"]))) {
      importRows.splice(index, 1);
      return HttpResponse.json({ ...row, removed: true });
    }
    const dropped = importOf({
      ...row,
      status: "CANCELLED",
      step: "DONE",
      staged: [],
    });
    importRows[index] = dropped;
    return HttpResponse.json({ ...dropped, removed: false });
  }),
  http.post("/platform/imports", async ({ request }) => {
    const body = (await request.json()) as {
      target_entity: string;
      filename: string;
      content: string;
    };
    const made = importOf({
      id: "imp-new",
      reference: "IMP-000300",
      status: "DRAFT",
      step: "MAPPING",
      filename: body.filename,
      target_entity: body.target_entity,
      target_label: body.target_entity === "project" ? "Projects" : "Customers",
      staged: importStaged,
      blank_rows: 0,
    });
    importRows.unshift(made);
    return HttpResponse.json(importDetail(made), { status: 201 });
  }),
  http.get("/platform/imports", ({ request }) => {
    const query = new URL(request.url).searchParams;
    const status = query.get("status") ?? "";
    const items = importRows.filter((row) => !status || row["status"] === status);
    return echo(request, {
      items,
      total: items.length,
      page: 1,
      page_size: 25,
      pages: 1,
      facets: {},
      columns: ["reference", "filename", "target_entity", "status", "created_at"],
    });
  }),
];
