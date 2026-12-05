import type { ExplorerResult } from "@/api/explorer";
import { PageHeader } from "@/components/PageHeader";
import { ConditionBuilder } from "@/components/explorer/ConditionBuilder";
import { ExplorerResults } from "@/components/explorer/ExplorerResults";

import { PreviewStage } from "./PreviewStage";
import { SAMPLE_TREE, TICKET_FIELDS } from "./sample";

const ROWS = [
  { id: "1", title: "Printer on fire in the north wing", status: "OPEN", priority: "CRITICAL", age_days: 1 },
  { id: "2", title: "Export finishes but the file is empty", status: "OPEN", priority: "HIGH", age_days: 3 },
  { id: "3", title: "VPN drops every twenty minutes", status: "OPEN", priority: "NORMAL", age_days: 9 },
  { id: "4", title: "Invoice copy for Northwind", status: "OPEN", priority: "LOW", age_days: 12 },
];

const RESULT: ExplorerResult = {
  items: ROWS, total: 38, page: 1, page_size: 4, pages: 10, sort: "age_days", order: "desc", resource_type: "ticket",
  columns: ["title", "status", "priority", "age_days"], fields: TICKET_FIELDS, facets: {},
  condition_text: "status is Open and (priority is any of High, Critical or age (days) more than 7)", rule_count: 3, query_text: "", searchable: ["title"],
};

/** The Data Explorer: the real rule builder holding a saved question, and the real results under it. */
export default function RulesPreview() {
  return (
    <PreviewStage>
      <PageHeader title={<>Data <em>Explorer</em></>} subtitle="Tickets · 38 match · saved as “Urgent and ageing tickets”" />
      <ConditionBuilder fields={TICKET_FIELDS} value={SAMPLE_TREE} onChange={() => undefined} />
      <div className="nx-ob-stage-gap" />
      <ExplorerResults result={RESULT} view="table" loading={false} rows={ROWS} onPage={() => undefined} onSort={() => undefined} onPreview={() => undefined} onOpen={() => undefined} />
    </PreviewStage>
  );
}
