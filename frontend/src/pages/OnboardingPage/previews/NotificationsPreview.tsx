import { PageHeader } from "@/components/PageHeader";
import { NotificationList } from "@/pages/NotificationsPage/parts/NotificationList";
import type { NotificationsPageData } from "@/pages/NotificationsPage/useNotificationsPage";

import { PreviewStage } from "./PreviewStage";

const ago = (minutes: number) => new Date(Date.now() - minutes * 60_000).toISOString();
const item = (id: string, category: string, severity: string, title: string, body: string, actor: string, minutes: number, read = false) =>
  ({ id, category, severity, title, body, actor_label: actor, link: "/tickets", is_read: read, created_at: ago(minutes), group_count: 1, group_key: null });

const TODAY = [
  item("1", "MENTION", "INFO", "Otto mentioned you on TIC-00041", "“@Ada can you check the printer vendor?”", "Otto Operator", 5),
  item("2", "APPROVAL", "WARNING", "A discount of 18% waits for your approval", "ORD-10422 · Northwind DACH", "Workflow", 70),
];
const EARLIER = [
  item("3", "SECURITY", "CRITICAL", "A new sign-in from Lisbon", "Chrome on macOS · not you? Sign out everywhere.", "Security", 60 * 26),
  item("4", "ASSIGNMENT", "INFO", "You were assigned PLAT-00042", "Retire password sign-in", "Mara Manager", 60 * 30, true),
];

/** The notification centre: the real list, grouped by day, with unread marked. */
export default function NotificationsPreview() {
  const noop = () => undefined;
  const mutation = { mutate: noop, isPending: false };
  const view = {
    modal: { confirm: noop }, grouped: false, page: 1, pageSize: 20, listing: { isLoading: false }, setRead: mutation, remove: mutation, markAll: mutation,
    set: noop, filterCount: 0, clearFilters: noop, items: [...TODAY, ...EARLIER], total: 4, openItem: noop,
    days: [{ label: "Today", items: TODAY }, { label: "Earlier", items: EARLIER }],
  } as unknown as NotificationsPageData;
  return (
    <PreviewStage>
      <PageHeader title="Notifications" subtitle="3 unread" />
      <NotificationList view={view} />
    </PreviewStage>
  );
}
