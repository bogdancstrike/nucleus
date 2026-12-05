import type { GlobalGroup } from "@/api/search";
import { PageHeader } from "@/components/PageHeader";
import { SearchResults } from "@/pages/GlobalSearchPage/SearchResults";
import type { GlobalSearchModel } from "@/pages/GlobalSearchPage/useGlobalSearch";

import { PreviewStage } from "./PreviewStage";

const hit = (id: string, resource_type: string, label: string, summary: string, matched_label = "", snippet = "") =>
  ({ id, resource_type, label, summary, score: 1, matched_field: "", matched_label, snippet });

const GROUPS: GlobalGroup[] = [
  { resource_type: "customer", label: "Customers", description: "", path: "/customers", has_more: false, items: [hit("c1", "customer", "Northwind DACH", "Enterprise · Berlin · Mara Manager"), hit("c2", "customer", "Northwind Retail Benelux", "Mid-market · Rotterdam")] },
  { resource_type: "ticket", label: "Tickets", description: "", path: "/tickets", has_more: true, items: [hit("t1", "ticket", "TIC-00041 · Printer on fire", "Open · Critical", "Description", "Raised by Lars at Northwind DACH, north wing")] },
];

/** Global search: the real results list, grouped by dataset, the term marked where it matched. */
export default function SearchPreview() {
  const model = {
    term: "northwind", cursor: 0, setCursor: () => undefined, listRef: { current: null }, open: () => undefined, tooShort: false,
    results: { isLoading: false, data: { query: "northwind", total: 3, groups: GROUPS } },
    flattened: GROUPS.flatMap((group) => group.items), shown: GROUPS,
  } as unknown as GlobalSearchModel;
  return (
    <PreviewStage>
      <PageHeader title={<>Global <em>search</em></>} subtitle="“northwind” · 3 results in 2 datasets" />
      <SearchResults m={model} />
    </PreviewStage>
  );
}
