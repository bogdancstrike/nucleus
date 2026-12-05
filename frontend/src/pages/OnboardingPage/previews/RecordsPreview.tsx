import type { ExplorerField, ExplorerResult } from "@/api/explorer";
import { PageHeader } from "@/components/PageHeader";
import { StatCard } from "@/components/StatCard";
import { ExplorerResults } from "@/components/explorer/ExplorerResults";

import { PreviewStage } from "./PreviewStage";

const field = (name: string, label: string, kind: ExplorerField["kind"]): ExplorerField =>
  ({ name, label, kind, operators: [], choices: [], sortable: true, filterable: true, searchable: kind === "text", facet: false });
const FIELDS = [field("name", "Account", "text"), field("segment", "Segment", "enum"), field("owner", "Owner", "text"), field("status", "Status", "enum"), field("revenue", "Revenue", "number")];
const ROWS = [
  { id: "1", name: "Northwind DACH", segment: "ENTERPRISE", owner: "Mara Manager", status: "ACTIVE", revenue: 402100 },
  { id: "2", name: "Halcyon Solutions", segment: "ENTERPRISE", owner: "Ada Administrator", status: "ACTIVE", revenue: 1200000 },
  { id: "3", name: "Cobalt Partners", segment: "MID_MARKET", owner: "Otto Operator", status: "AT_RISK", revenue: 88400 },
  { id: "4", name: "Lumen Retail", segment: "SMB", owner: "Lars Holm", status: "CHURNED", revenue: 12900 },
];
const RESULT: ExplorerResult = {
  items: ROWS, total: 1204, page: 1, page_size: 4, pages: 301, sort: "revenue", order: "desc", resource_type: "customer",
  columns: FIELDS.map((f) => f.name), fields: FIELDS, facets: {}, condition_text: "", rule_count: 0, query_text: "", searchable: ["name"],
};

/** A records page — customers here — with its headline numbers and the real results table. */
export default function RecordsPreview() {
  return (
    <PreviewStage>
      <PageHeader title="Customers" subtitle="1,204 accounts · 18 renewals this month" />
      <div className="nx-ob-stage-stats">
        <StatCard label="Active accounts" value={1104} trend="up" polarity="up_is_good" changePercent={3} previous={1072} />
        <StatCard label="At risk" value={37} trend="down" polarity="down_is_good" changePercent={8} previous={40} />
        <StatCard label="Revenue this year" value={8_420_000} unit="EUR" trend="up" polarity="up_is_good" changePercent={11} previous={7_590_000} />
      </div>
      <ExplorerResults result={RESULT} view="table" loading={false} rows={ROWS} onPage={() => undefined} onSort={() => undefined} onPreview={() => undefined} onOpen={() => undefined} />
    </PreviewStage>
  );
}
