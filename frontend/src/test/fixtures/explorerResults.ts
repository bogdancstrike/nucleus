/** Query results, dataset insights and global search answers. */

import { entityFacets, entityRows, explorerCatalogue } from "./explorerCatalogue";

/** The query response for any dataset, honouring the status filter a board sends. */
export function entityResult(body: {
  resource_type?: string;
  filters?: Record<string, unknown>;
  columns?: string[];
}) {
  const key = String(body.resource_type ?? "task");
  const resource = explorerCatalogue.items.find((item) => item.key === key);
  const status = body.filters?.["status"];
  const items = (entityRows[key] ?? []).filter(
    (row) => !status || row["status"] === status,
  );
  return {
    items,
    total: items.length,
    page: 1,
    page_size: 25,
    pages: 1,
    sort: resource?.default_sort ?? "updated_at",
    order: "desc",
    resource_type: key,
    columns: body.columns ?? resource?.default_columns ?? [],
    fields: resource?.fields ?? [],
    facets: entityFacets[key] ?? {},
    condition_text: "",
    rule_count: 0,
    query_text: "",
    searchable: [],
  };
}

/** The declared metrics, breakdowns and trend for any dataset. */
export function entityInsights(resourceType = "task") {
  const facets = entityFacets[resourceType] ?? {};
  return {
    resource_type: resourceType,
    total: (entityRows[resourceType] ?? []).length,
    metrics: [
      { key: "total", label: "Records", value: 42, format: "number", hint: "", filter: {} },
      { key: "revenue", label: "Revenue", value: 1250000, format: "currency", hint: "", filter: {} },
      { key: "share", label: "Breached", value: 12.5, format: "percent", hint: "", filter: {} },
      { key: "open", label: "Open", value: 7, format: "number", hint: "", filter: { status: ["OPEN"] } },
    ],
    breakdowns: Object.entries(facets).map(([name, values]) => ({
      field: name,
      label: name,
      series: values.map((facet) => ({ name: facet.value, value: facet.count })),
      distinct: values.length,
    })),
    trend: {
      field: "created_at",
      label: "Created",
      measure: "count",
      series: [
        { name: "2026-09-01", value: 3 },
        { name: "2026-09-02", value: 5 },
        { name: "2026-09-03", value: 4 },
      ],
    },
  };
}

export const explorerResult = {
  items: [{ id: "task-1", reference: "TSK-001", title: "Review customer migration", status: "IN_PROGRESS", priority: "HIGH", due_date: "2026-09-10T12:00:00Z" }],
  total: 1,
  page: 1,
  page_size: 25,
  pages: 1,
  sort: "updated_at",
  order: "desc",
  resource_type: "task",
  columns: ["reference", "title", "status", "priority", "due_date"],
  fields: explorerCatalogue.items[0]!.fields,
  facets: {
    status: [{ value: "IN_PROGRESS", count: 1 }],
    priority: [{ value: "HIGH", count: 1 }],
  },
  condition_text: "",
  rule_count: 0,
  query_text: "",
  searchable: ["reference", "title"],
};

/** Global search, so the explorer's box has something to offer beside the dataset. */
export const globalResults = {
  query: "",
  total: 0,
  groups: [] as Array<Record<string, unknown>>,
  truncated: false,
};

/**
 * A search that found something — two datasets, one of which the router serves
 * no record page for.
 *
 * That second group is the point: the palette has to send a `file` hit to the
 * explorer and a `task` hit to its own page, and a fixture with only entity
 * hits could not tell the two apart (§31).
 */
export const globalHits = {
  query: "migration",
  total: 2,
  truncated: false,
  groups: [
    {
      resource_type: "task",
      label: "Tasks",
      description: "Work items",
      path: "/tasks",
      has_more: false,
      items: [
        {
          id: "task-1",
          resource_type: "task",
          label: "TSK-00042",
          summary: "Review customer migration",
          score: 120,
          matched_field: "title",
          matched_label: "Title",
          snippet: "Review customer migration",
        },
      ],
    },
    {
      resource_type: "file",
      label: "Files",
      description: "Documents",
      path: "/files",
      has_more: false,
      items: [
        {
          id: "file-1",
          resource_type: "file",
          label: "migration-plan.pdf",
          summary: "2.1 MB",
          score: 60,
          matched_field: "name",
          matched_label: "Name",
          snippet: "migration-plan.pdf",
        },
      ],
    },
  ],
};
