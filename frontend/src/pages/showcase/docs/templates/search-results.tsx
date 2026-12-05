import { Card, Col, Input, List, Row, Segmented, Tag } from "antd";
import { SearchOutlined } from "@ant-design/icons";
import { useState } from "react";

import { HighlightedText } from "@/components/HighlightedText";
import { PageHeader } from "@/components/PageHeader";
import { useUrlParam } from "@/framework";

const RESULTS = [
  { kind: "Tickets", title: "Printer on fire in the north wing", ref: "TIC-00041", snippet: "Smoke from the printer near the fire exit; facilities called." },
  { kind: "Tickets", title: "Fire door alarm sounds at random", ref: "TIC-00057", snippet: "The fire door on floor 3 triggers the alarm twice a day." },
  { kind: "Tasks", title: "Replace the fire alarm panel", ref: "PLAT-00087", snippet: "Quote from the vendor attached; due before the fire inspection." },
  { kind: "Files", title: "fire-drill-2026.pdf", ref: "Facilities", snippet: "Annual fire drill plan, assembly points and wardens." },
  { kind: "Customers", title: "Firefly Logistics", ref: "CUS-01102", snippet: "Mid-market · Hamburg · owner Mara Manager" },
];
const KINDS = ["All", "Tickets", "Tasks", "Files", "Customers"];

export default function SearchResultsTemplate() {
  // The term and the kind are in the address: a search can be shared, and Back undoes a filter.
  const [term, setTerm] = useUrlParam<string>("q", { fallback: "fire" });
  const [kind, setKind] = useUrlParam("kind", { fallback: "All", allowed: KINDS });
  const [draft, setDraft] = useState(term);
  const shown = RESULTS.filter((result) => kind === "All" || result.kind === kind);
  return (
    <div className="nx-ad">
      <PageHeader title={<>Global <em>search</em></>} subtitle={`${shown.length} results for “${term}” across every record type`} />
      <div className="nx-ad-bar" role="search">
        <Input.Search className="nx-ad-grow" prefix={<SearchOutlined />} value={draft} onChange={(event) => setDraft(event.target.value)} onSearch={(value) => setTerm(value)} aria-label="Search everything" />
      </div>
      <Segmented aria-label="Record type" value={kind} onChange={(value) => setKind(value)} options={KINDS.map((value) => ({ value, label: value === "All" ? `All · ${RESULTS.length}` : `${value} · ${RESULTS.filter((r) => r.kind === value).length}` }))} />
      <Row gutter={[14, 14]}>
        <Col xs={24}>
          <Card className="nx-ad-panel">
            <List dataSource={shown} renderItem={(result) => (
              <List.Item extra={<Tag bordered={false}>{result.kind}</Tag>}>
                <List.Item.Meta title={<HighlightedText text={result.title} term={term} />} description={<><span className="nx-doc-muted">{result.ref} · </span><HighlightedText text={result.snippet} term={term} /></>} />
              </List.Item>
            )} />
          </Card>
        </Col>
      </Row>
    </div>
  );
}
