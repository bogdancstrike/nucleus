/** Sample data shared by more than one preview. Static, invented, and never sent anywhere. */
import type { ExplorerField } from "@/api/explorer";
import type { QueryNode } from "@/components/explorer/queryTree";

const field = (name: string, label: string, kind: ExplorerField["kind"], operators: string[], choices: string[] = []): ExplorerField => ({
  name, label, kind, operators, choices, sortable: true, filterable: true, searchable: kind === "text", facet: kind === "enum",
});

/** A ticket dataset's fields, as the explorer's catalogue declares them. */
export const TICKET_FIELDS: ExplorerField[] = [
  field("title", "Title", "text", ["eq", "contains", "starts"]),
  field("status", "Status", "enum", ["eq", "ne", "in", "not_in"], ["OPEN", "IN_PROGRESS", "RESOLVED"]),
  field("priority", "Priority", "enum", ["eq", "ne", "in", "not_in"], ["LOW", "NORMAL", "HIGH", "CRITICAL"]),
  field("age_days", "Age (days)", "number", ["eq", "gt", "lt", "between"]),
];

const rule = (id: string, name: string, operator: string, value: unknown[]): QueryNode => ({ id, type: "rule", properties: { field: name, operator, value } });

/** Status is open AND (priority is high or critical OR older than seven days). */
export const SAMPLE_TREE: QueryNode = {
  id: "root",
  type: "group",
  properties: { conjunction: "AND", not: false },
  children1: {
    a: rule("a", "status", "select_equals", ["OPEN"]),
    g: {
      id: "g",
      type: "group",
      properties: { conjunction: "OR", not: false },
      children1: {
        b: rule("b", "priority", "select_any_in", [["HIGH", "CRITICAL"]]),
        c: rule("c", "age_days", "greater", [7]),
      },
    },
  },
};
