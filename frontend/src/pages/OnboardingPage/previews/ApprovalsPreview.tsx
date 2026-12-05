import type { Approval } from "@/api/approvals";
import { PageHeader } from "@/components/PageHeader";
import { ApprovalRow } from "@/pages/decisions/ApprovalsPage/ApprovalRow";
import "@/styles/decisions.css";

import { PreviewStage } from "./PreviewStage";

const ago = (hours: number) => new Date(Date.now() - hours * 3_600_000).toISOString();
const person = (name: string) => ({ id: name, name });
const request = (id: string, kind: string, icon: string, title: string, who: string, hours: number, standing: Approval["standing"]) => ({
  id, reference: `APR-${id.padStart(5, "0")}`, kind, kind_label: kind, icon, status: "PENDING", title, summary: "", requester: person(who), assignee: null,
  decided_by: null, subject_type: null, subject_id: null, subject_label: null, link: null, created_at: ago(hours), due_at: null, decided_at: null,
  decision_comment: "", age_hours: hours, due_in_hours: standing === "overdue" ? -4 : 20, standing, can_decide: true, can_withdraw: false, mine: false,
}) as unknown as Approval;

const ITEMS = [
  request("12", "Discount", "percent", "Discount of 18% on ORD-10422", "Otto Operator", 2, "ok"),
  request("11", "Expense", "receipt", "Expense claim · €412 travel to Lyon", "Lars Holm", 26, "due_soon"),
  request("9", "Contract change", "file", "Halcyon renewal · new payment terms", "Mara Manager", 75, "overdue"),
];

/** The approvals inbox: the real queue rows, each with approve and reject. */
export default function ApprovalsPreview() {
  const noop = () => undefined;
  const queue = { selected: [], setSelected: noop, quick: { mutate: noop, isPending: false }, ask: noop } as never;
  return (
    <PreviewStage>
      <PageHeader title="Approvals" subtitle="3 waiting on you · 1 overdue" />
      <div className="nx-td-list">
        {ITEMS.map((item) => <ApprovalRow key={item.id} item={item} scope="inbox" queue={queue} onOpen={noop} />)}
      </div>
    </PreviewStage>
  );
}
