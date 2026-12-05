/** The analysis catalogue and results, and saved reports. */

import { DOCUMENT_SEED, recordTags, renderedDocuments, savedDocuments } from "./documentsAndComments";

/**
 * The analysis catalogue and one result, in the shape `services/analysis.py`
 * publishes them (§2, §28, §44).
 *
 * Written from the same declarations the explorer fixture uses, so a test
 * cannot group by a column the real catalogue would never offer.
 */
export const analysisCatalogue = {
  datasets: [
    {
      key: "order",
      label: "Orders",
      description: "Commercial transactions and payment state.",
      path: "/orders",
      dimensions: [
        { name: "status", label: "Status", kind: "enum", choices: ["CONFIRMED", "PENDING"] },
        { name: "channel", label: "Channel", kind: "enum", choices: ["PORTAL", "DIRECT"] },
        { name: "placed_at", label: "Placed at", kind: "datetime", choices: [] },
      ],
      measures: [{ name: "total", label: "Total" }, { name: "item_count", label: "Items" }],
      dates: [{ name: "placed_at", label: "Placed at" }],
      default_date: "placed_at",
    },
    {
      key: "ticket",
      label: "Tickets",
      description: "Support demand and SLA health.",
      path: "/tickets",
      dimensions: [
        { name: "severity", label: "Severity", kind: "enum", choices: ["CRITICAL", "MINOR"] },
        { name: "status", label: "Status", kind: "enum", choices: ["OPEN", "RESOLVED"] },
      ],
      measures: [{ name: "resolution_minutes", label: "Resolution minutes" }],
      dates: [{ name: "created_at", label: "Created" }],
      default_date: "created_at",
    },
  ],
  aggregations: [
    { key: "count", label: "Count", format: "number" },
    { key: "sum", label: "Sum", format: "number" },
    { key: "avg", label: "Avg", format: "number" },
  ],
  granularities: ["day", "week", "month", "quarter", "year"],
  periods: [
    { key: "last_30_days", label: "Last 30 days", days: 30 },
    { key: "last_90_days", label: "Last 90 days", days: 90 },
    { key: "last_365_days", label: "Last 365 days", days: 365 },
  ],
};

/** One analysis result, shaped by the request so a test can assert the query. */
export function analysisResult(body: {
  resource_type?: string;
  dimensions?: (string | { field: string; granularity?: string })[];
  measures?: { aggregation: string; field?: string }[];
  period?: string;
}) {
  const dataset =
    analysisCatalogue.datasets.find((item) => item.key === body.resource_type) ??
    analysisCatalogue.datasets[0]!;
  const dimensions = (body.dimensions ?? []).map((entry) =>
    typeof entry === "string" ? { field: entry, granularity: "" } : { field: entry.field, granularity: entry.granularity ?? "" },
  );
  const measures = (body.measures ?? [{ aggregation: "count" }]).map((measure) =>
    measure.aggregation === "count"
      ? { key: "count", label: "record count", aggregation: "count", field: "", format: "number" }
      : {
          key: `${measure.aggregation}:${measure.field ?? ""}`,
          label: `total ${measure.field ?? ""}`,
          aggregation: measure.aggregation,
          field: measure.field ?? "",
          format: "number",
        },
  );
  const keysFor = (index: number) =>
    dimensions[0]?.granularity ? ["2026-08-01", "2026-09-01"][index]! : ["CONFIRMED", "PENDING"][index]!;
  const rows = dimensions.length
    ? [0, 1].map((index) => ({
        keys: [keysFor(index), ...(dimensions.length > 1 ? ["PORTAL"] : [])],
        values: Object.fromEntries(measures.map((m) => [m.key, index === 0 ? 120 : 80])),
      }))
    : [{ keys: [], values: Object.fromEntries(measures.map((m) => [m.key, 200])) }];

  return {
    resource_type: dataset.key,
    resource_label: dataset.label,
    path: dataset.path,
    dimensions: dimensions.map((item) => ({
      field: item.field,
      label: dataset.dimensions.find((d) => d.name === item.field)?.label ?? item.field,
      kind: "enum",
      granularity: item.granularity,
    })),
    measures,
    rows,
    totals: Object.fromEntries(measures.map((m) => [m.key, 200])),
    matched: 200,
    truncated: false,
    other: null,
    period: { key: body.period ?? "all_time", field: dataset.default_date, from: null, to: null },
    description: `record count of ${dataset.label.toLowerCase()}`,
    generated_at: "2026-09-06T12:00:00Z",
  };
}

/**
 * Saved reports, in a store the handlers actually mutate (§28).
 *
 * A fixed array would let a "create then see it in the list" test pass while
 * the page never re-read anything: the list has to change because the write
 * changed it, which is the behaviour worth asserting.
 */
export const savedReports: Record<string, unknown>[] = [
  {
    id: "report-1",
    name: "Revenue by channel",
    description: "Where the money comes from",
    resource_type: "order",
    scope: "PRIVATE",
    owner: { id: "user-1", name: "Ada Administrator", email: "admin@nucleus.example" },
    can_edit: true,
    members: [],
    dimensions: [{ field: "channel", granularity: "" }],
    metrics: [{ aggregation: "sum", field: "total" }],
    filters: {},
    condition_tree: null,
    period: "last_90_days",
    visualization: "bar",
    sort: null,
    order: "desc",
    schedule: null,
    is_favorite: false,
    run_count: 3,
    last_run_at: "2026-09-05T09:00:00Z",
    created_at: "2026-08-01T09:00:00Z",
    updated_at: "2026-09-05T09:00:00Z",
  },
  {
    id: "report-2",
    name: "Tickets by severity",
    description: null,
    resource_type: "ticket",
    scope: "PUBLIC",
    owner: { id: "user-2", name: "Mara Manager", email: "manager@nucleus.example" },
    can_edit: false,
    members: [],
    dimensions: [{ field: "severity", granularity: "" }],
    metrics: [{ aggregation: "count", field: "" }],
    filters: {},
    condition_tree: null,
    period: "all_time",
    visualization: "pie",
    sort: null,
    order: "desc",
    schedule: null,
    is_favorite: false,
    run_count: 0,
    last_run_at: null,
    created_at: "2026-08-02T09:00:00Z",
    updated_at: "2026-08-02T09:00:00Z",
  },
];

export const REPORT_SEED = JSON.parse(JSON.stringify(savedReports)) as Record<string, unknown>[];

/** Puts the store back, so one test's write cannot decide another's list. */
export function resetReports(): void {
  savedReports.length = 0;
  savedReports.push(...(JSON.parse(JSON.stringify(REPORT_SEED)) as Record<string, unknown>[]));
  savedDocuments.length = 0;
  savedDocuments.push(
    ...(JSON.parse(JSON.stringify(DOCUMENT_SEED)) as Record<string, unknown>[]),
  );
  renderedDocuments.length = 0;
  recordTags.clear();
  recordTags.add("urgent");
}
