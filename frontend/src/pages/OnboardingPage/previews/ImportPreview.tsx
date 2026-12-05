import { Steps } from "antd";

import type { ImportDetail, ImportTarget } from "@/api/imports";
import { PageHeader } from "@/components/PageHeader";
import { MappingCard } from "@/pages/ImportPage/MappingCard";
import { PreviewTable } from "@/pages/ImportPage/PreviewTable";

import { PreviewStage } from "./PreviewStage";

const COLUMNS = [
  { index: 0, name: "company_name", samples: ["Northwind DACH", "Halcyon"] },
  { index: 1, name: "vat", samples: ["DE811907980", "FR40303265045"] },
  { index: 2, name: "segment", samples: ["Enterprise", "Mid-market"] },
];
const problem = { line: 4, column: "vat", field: "vat_id", value: "DE81190", message: "Not a valid VAT number" };
const RUN = {
  id: "run", detected_columns: COLUMNS, column_mapping: { company_name: "name", vat: "vat_id", segment: "segment" }, unmapped_required: [],
  error_count: 16, errors: [problem], preview_total: 1200,
  preview: [
    { line: 2, source: { company_name: "Northwind DACH", vat: "DE811907980", segment: "Enterprise" }, values: {}, problems: [] },
    { line: 3, source: { company_name: "Halcyon", vat: "FR40303265045", segment: "Mid-market" }, values: {}, problems: [] },
    { line: 4, source: { company_name: "Cobalt Partners", vat: "DE81190", segment: "SMB" }, values: {}, problems: [problem] },
  ],
} as unknown as ImportDetail;
const TARGET: ImportTarget = {
  key: "customer", label: "Customers", description: "", required: ["name"],
  fields: [
    { name: "name", label: "Name", kind: "text", required: true, choices: [] },
    { name: "vat_id", label: "VAT number", kind: "text", required: false, choices: [] },
    { name: "segment", label: "Segment", kind: "enum", required: false, choices: ["Enterprise", "Mid-market", "SMB"] },
  ],
} as unknown as ImportTarget;

/** An import: the real column mapping and the real preview, a bad row marked before anything is written. */
export default function ImportPreview() {
  const noop = () => undefined;
  return (
    <PreviewStage>
      <PageHeader title="Import" subtitle="customers.csv · 1,200 rows · into Customers" />
      <Steps size="small" current={1} items={[{ title: "File" }, { title: "Columns" }, { title: "Check" }, { title: "Import" }]} />
      <div className="nx-ob-stage-gap" />
      <MappingCard run={RUN} target={TARGET} mapping={RUN.column_mapping} onMap={noop} onCheck={noop} checking={false} onDiscard={noop} />
      <div className="nx-ob-stage-gap" />
      <PreviewTable run={RUN} />
    </PreviewStage>
  );
}
