/** Exports somebody asked for. */



// ── Exports (§30) ───────────────────────────────────────────────────────
//
// The four situations this page has to keep apart, one row each: a file ready
// to download, one still being produced, one that failed, and one that stalled.
// The last is the one worth having a fixture for — it is what a restart
// mid-export leaves behind, and it looks like the second unless the page says
// otherwise.
//
// Every derived field is computed here the way `services/exports.py` computes
// it, so a fixture cannot assert something the server would never send.

export const exportRows: Record<string, unknown>[] = [];

export function exportOf(overrides: Record<string, unknown>): Record<string, unknown> {
  const row = {
    resource_type: "ticket",
    format: "csv",
    description: "Tickets",
    columns: ["reference", "status"],
    rows: null,
    size_bytes: null,
    checksum: null,
    requested_at: "2026-09-08T09:00:00Z",
    started_at: null,
    finished_at: null,
    duration_ms: null,
    progress: 0,
    attempt: 1,
    max_attempts: 1,
    error_message: null,
    ran_as: "greenlet",
    expires_at: null,
    expired: false,
    stalled: false,
    log_lines: [],
    ...overrides,
  } as Record<string, unknown>;

  // Derived exactly as the service derives it. Two separate questions: whether
  // there is a file, and whether asking for it now would give one. A discard
  // clears the first and keeps `rows`/`size_bytes`, which are the history — so
  // a fixture that nulled them drifted from the server and hid a bug in the
  // page's second press until the end-to-end suite found it.
  row["has_file"] = row["has_file"] ?? row["status"] === "SUCCEEDED";
  row["downloadable"] =
    row["has_file"] === true && row["status"] === "SUCCEEDED" && !row["expired"];
  return row;
}

export function seedExports(): void {
  exportRows.length = 0;
  exportRows.push(
    exportOf({
      id: "exp-ready", reference: "EXP-000101", name: "Tickets — CSV",
      status: "SUCCEEDED", rows: 1284, size_bytes: 90_112,
      description: "Tickets where status is OPEN",
      finished_at: "2026-09-08T09:01:00Z", duration_ms: 4200, progress: 100,
      expires_at: "2026-09-15T09:01:00Z",
      log_lines: [
        { at: "2026-09-08T09:00:00Z", level: "INFO", message: "accepted: 1,284 rows to write" },
        { at: "2026-09-08T09:01:00Z", level: "INFO", message: "finished" },
      ],
    }),
    exportOf({
      id: "exp-working", reference: "EXP-000102", name: "Orders — XLSX",
      status: "RUNNING", format: "xlsx", resource_type: "order",
      description: "Orders", progress: 40, has_file: false,
      started_at: "2026-09-08T09:05:00Z",
    }),
    exportOf({
      id: "exp-failed", reference: "EXP-000103", name: "Projects — JSON",
      status: "FAILED", format: "json", resource_type: "project", has_file: false,
      description: "Projects",
      error_message: "RuntimeError: the bucket said no",
      finished_at: "2026-09-08T09:06:00Z",
      log_lines: [
        { at: "2026-09-08T09:06:00Z", level: "ERROR", message: "failed: the bucket said no" },
      ],
    }),
    // Queued, and old enough that nothing is going to pick it up. The row a
    // spinner would misrepresent forever.
    exportOf({
      id: "exp-stalled", reference: "EXP-000104", name: "Customers — CSV",
      status: "QUEUED", resource_type: "customer", description: "Customers",
      requested_at: "2026-09-07T09:00:00Z", stalled: true, has_file: false,
    }),
    // Finished, and its file has passed the retention window.
    exportOf({
      id: "exp-expired", reference: "EXP-000105", name: "Tickets — CSV",
      status: "SUCCEEDED", rows: 90, size_bytes: 4_096, description: "Tickets",
      finished_at: "2026-08-01T09:00:00Z", expires_at: "2026-08-08T09:00:00Z",
      expired: true, progress: 100,
    }),
  );
}

seedExports();

export function resetExports(): void {
  seedExports();
}

export const exportDatasets = [
  {
    key: "ticket", label: "Tickets", description: "Support queue.",
    columns: ["reference", "status"],
    fields: [
      { name: "reference", label: "Reference", kind: "text" },
      { name: "status", label: "Status", kind: "enum" },
    ],
  },
  {
    key: "order", label: "Orders", description: "Sales orders.",
    columns: ["reference", "total"],
    fields: [{ name: "reference", label: "Reference", kind: "text" }],
  },
];

/** The row count a dataset answers with, so `estimate` is not one constant. */
export const exportSizes: Record<string, number> = { ticket: 1284, order: 184_203 };

export function exportCatalogue(): Record<string, unknown> {
  const statuses = [...new Set(exportRows.map((row) => String(row["status"])))].sort();
  return {
    datasets: exportDatasets,
    formats: [
      { key: "csv", label: "CSV", content_type: "text/csv; charset=utf-8", maximum: 100_000 },
      { key: "json", label: "JSON", content_type: "application/json", maximum: 100_000 },
      { key: "xlsx", label: "XLSX", content_type: "application/vnd.ms-excel", maximum: 20_000 },
    ],
    max_rows: 100_000,
    streams_up_to: 50_000,
    retention_days: 7,
    pending_limit: 3,
    pending: exportRows.filter(
      (row) => !row["stalled"] && ["QUEUED", "RUNNING"].includes(String(row["status"])),
    ).length,
    stalled: exportRows.filter((row) => row["stalled"]).length,
    statuses: statuses.map((key) => ({
      key,
      count: exportRows.filter((row) => row["status"] === key).length,
    })),
    total: exportRows.length,
    expired: exportRows.filter((row) => row["expired"]).length,
    ready: exportRows.filter((row) => row["downloadable"]).length,
  };
}
