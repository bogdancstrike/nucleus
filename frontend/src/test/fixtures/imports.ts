/** Import runs: files, mappings and preview rows. */


// ── Import wizard (§29) ─────────────────────────────────────────────────
//
// A draft mid-mapping, one checked with rows to fix, and one finished — the
// three states the wizard has to render differently. Every derived field is
// computed the way `services/imports.py` computes it, so a fixture cannot
// assert something the server would never send. The lesson from `/exports`:
// a fixture that derives a field its own way hides exactly the bug it was
// written to catch.

export const importRows: Record<string, unknown>[] = [];

export const importColumns = [
  { index: 0, name: "Name", samples: ["Acme Ltd", "Globex", "Initech"] },
  { index: 1, name: "Email", samples: ["a@acme.test", "b@globex.test"] },
  { index: 2, name: "Segment", samples: ["SMB", "ENTERPRISE"] },
  { index: 3, name: "legacy_ref", samples: ["L-001", "L-002"] },
];

export const importStaged = [
  { Name: "Acme Ltd", Email: "a@acme.test", Segment: "SMB", legacy_ref: "L-001" },
  { Name: "Globex", Email: "b@globex.test", Segment: "NOT-A-SEGMENT", legacy_ref: "L-002" },
  { Name: "", Email: "", Segment: "", legacy_ref: "L-003" },
];

export function importOf(overrides: Record<string, unknown>): Record<string, unknown> {
  const row = {
    filename: "customers.csv",
    target_entity: "customer",
    target_label: "Customers",
    delimiter: ",",
    total_rows: 3,
    valid_rows: 0,
    invalid_rows: 0,
    skipped_rows: 0,
    imported_rows: 0,
    detected_columns: importColumns,
    column_mapping: { Name: "name", Email: "email", Segment: "segment" },
    unmapped_required: [],
    errors: [],
    created_at: "2026-09-08T09:00:00Z",
    completed_at: null,
    ...overrides,
  } as Record<string, unknown>;

  // Derived exactly as the service derives them.
  row["error_count"] = (row["errors"] as unknown[]).length;
  row["can_execute"] =
    row["status"] === "VALIDATED" &&
    Number(row["valid_rows"]) > 0 &&
    (row["unmapped_required"] as string[]).length === 0;
  // Letting it go does something unless it is writing — a finished run's
  // record can still be removed. And `holds_file` is what decides which of
  // the two presses the next one is, said rather than inferred.
  row["can_discard"] = row["status"] !== "RUNNING";
  row["holds_file"] = ((row["staged"] as unknown[] | undefined) ?? []).length > 0;
  return row;
}

export function seedImports(): void {
  importRows.length = 0;
  importRows.push(
    importOf({
      id: "imp-draft", reference: "IMP-000201", status: "DRAFT", step: "MAPPING",
      staged: importStaged,
    }),
    importOf({
      id: "imp-checked", reference: "IMP-000202", status: "VALIDATED", step: "PREVIEW",
      valid_rows: 1, invalid_rows: 1, skipped_rows: 1,
      errors: [
        {
          line: 3, column: "Segment", field: "segment", value: "NOT-A-SEGMENT",
          message: "NOT-A-SEGMENT is not a segment this record can have.",
        },
      ],
      staged: importStaged,
    }),
    // Required field with no column: the state the execute must refuse.
    importOf({
      id: "imp-unmapped", reference: "IMP-000203", status: "DRAFT", step: "MAPPING",
      column_mapping: { Email: "email" },
      unmapped_required: ["name"],
      staged: importStaged,
    }),
    importOf({
      id: "imp-done", reference: "IMP-000204", status: "COMPLETED", step: "DONE",
      valid_rows: 2, invalid_rows: 1, skipped_rows: 0, imported_rows: 2,
      completed_at: "2026-09-08T09:05:00Z",
      // Finished, so it no longer holds the file — the rows became records.
      staged: [],
    }),
  );
}

seedImports();

export function resetImports(): void {
  seedImports();
}

/** The preview the detail endpoint builds, derived from the staged rows. */
export function importDetail(row: Record<string, unknown>): Record<string, unknown> {
  const staged = (row["staged"] as Record<string, string>[] | undefined) ?? [];
  const mapping = row["column_mapping"] as Record<string, string>;
  const errors = row["errors"] as Array<Record<string, unknown>>;
  const structural = errors.filter((problem) => !problem["column"]);
  return {
    ...row,
    // On every read, as the service derives it: attaching it only to the
    // answer that created the run made the page's note vanish at the first
    // refetch.
    dialect: {
      delimiter: row["delimiter"],
      label: "comma",
      consistent: structural.length === 0,
      note: structural.length
        ? `Read as comma-separated, but ${structural.length} lines disagree about how many columns there are.`
        : `Read as comma-separated, ${(row["detected_columns"] as unknown[]).length} columns.`,
    },
    preview: staged.map((source, index) => ({
      // The header is line 1, so the first data row is 2 — the number
      // somebody needs to find it in the spreadsheet.
      line: index + 2,
      source,
      values: Object.fromEntries(
        Object.entries(mapping).map(([column, field]) => [field, source[column]]),
      ),
      problems: errors.filter((problem) => problem["line"] === index + 2),
    })),
    preview_total: staged.length,
  };
}

export const importCatalogue = {
  targets: [
    {
      key: "customer",
      label: "Customers",
      description: "Accounts and their owners.",
      required: ["name"],
      fields: [
        { name: "name", label: "Name", kind: "text", required: true, choices: [],
          minimum: null, maximum: null, references: "" },
        { name: "email", label: "Email", kind: "text", required: false, choices: [],
          minimum: null, maximum: null, references: "" },
        { name: "segment", label: "Segment", kind: "enum", required: false,
          choices: ["SMB", "MID_MARKET", "ENTERPRISE"], minimum: null, maximum: null,
          references: "" },
      ],
    },
    {
      key: "project",
      label: "Projects",
      description: "Delivery work.",
      required: ["name"],
      fields: [
        { name: "name", label: "Name", kind: "text", required: true, choices: [],
          minimum: null, maximum: null, references: "" },
      ],
    },
  ],
  delimiters: [
    { key: ",", label: "comma" },
    { key: ";", label: "semicolon" },
    { key: "\t", label: "tab" },
    { key: "|", label: "pipe" },
  ],
  max_rows: 5000,
  max_bytes: 10 * 1024 * 1024,
  preview_rows: 50,
  open_limit: 5,
  open: 3,
  statuses: [
    { key: "DRAFT", count: 2 },
    { key: "VALIDATED", count: 1 },
    { key: "COMPLETED", count: 1 },
  ],
  steps: ["UPLOAD", "MAPPING", "PREVIEW", "EXECUTE", "DONE"],
  total: 4,
};
