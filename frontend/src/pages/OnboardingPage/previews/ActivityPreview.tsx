import { PageHeader } from "@/components/PageHeader";
import { FeedCard } from "@/pages/ActivityPage/parts/FeedCard";
import type { ActivityPageData } from "@/pages/ActivityPage/useActivityPage";

import { PreviewStage } from "./PreviewStage";

const ago = (minutes: number) => new Date(Date.now() - minutes * 60_000).toISOString();
const entry = (id: string, who: string, initials: string, summary: string, kind: string, label: string, minutes: number, changed: string[] = []) => ({
  id, occurred_at: ago(minutes), kind, kind_label: label, action: "update", actor: { id, name: who, initials },
  resource_type: "task", resource_id: id, resource_label: null, path: null, summary, changed,
});

const TODAY = [
  entry("1", "Ada Administrator", "AA", "moved PLAT-00038 to In progress", "update", "Change", 25, ["lane"]),
  entry("2", "Mara Manager", "MM", "commented on TIC-00041", "comment", "Comment", 90),
];
const YESTERDAY = [
  entry("3", "Otto Operator", "OO", "imported 1,184 customers from customers.csv", "create", "Created", 60 * 22),
  entry("4", "Lars Holm", "LH", "approved the discount on ORD-10422", "approval", "Approval", 60 * 26),
];

/** The activity feed: the real feed card, grouped by day. */
export default function ActivityPreview() {
  const view = {
    kind: null, resourceType: null, actorId: null, page: 1, set: () => undefined, feed: { data: { pages: 1 } },
    items: [...TODAY, ...YESTERDAY], days: [{ label: "Today", items: TODAY }, { label: "Yesterday", items: YESTERDAY }],
  } as unknown as ActivityPageData;
  return (
    <PreviewStage>
      <PageHeader title="Activity" subtitle="What happened across the records you may see" />
      <FeedCard view={view} />
    </PreviewStage>
  );
}
