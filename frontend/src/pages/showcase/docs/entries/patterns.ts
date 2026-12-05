/** Showcase entries for the Nucleus patterns: the composite pieces this platform builds its pages from. */

import type { DocEntry } from "@/pages/showcase/docs/registry";

export const patternsEntries: DocEntry[] = [
  // ── Nucleus patterns ───────────────────────────────────────────────────
  {
    id: "filter-bar",
    name: "Search bar & quick filters",
    group: "Nucleus patterns",
    purpose: "A glass bar of filled pills over a list, and chips with a dot, a label and a count.",
    when: ["Above every list. A chosen filter turns ink; chip counts come from the server's facets."],
    demos: [{ id: "filter-bar.pills", title: "Bar and chips" }],
    importLine: '<div className="nx-ad-bar">…</div> · <div className="nx-ad-segs">…</div>',
  },
  {
    id: "kpi-tile",
    name: "KPI tiles",
    group: "Nucleus patterns",
    purpose: "Plain counts in glass tiles, when there is no trend to show.",
    when: ["Summaries above a findings list. With a trend, use StatCard."],
    demos: [{ id: "kpi-tile.admin", title: "Three tiles" }],
    importLine: '<div className="nx-ad-tiles"><div className="nx-ad-tile">…</div></div>',
  },
  {
    id: "area-map",
    name: "Area map card",
    group: "Nucleus patterns",
    purpose: "A link card with an icon tile, a title, a badge and what the place is for.",
    when: ["Index pages that are maps of an area."],
    demos: [{ id: "admin-map.card", title: "Area cards" }],
    importLine: '<nav className="nx-ad-map"><Link className="nx-ad-mapcard">…</Link></nav>',
  },
  {
    id: "widget-card",
    name: "WidgetCard",
    group: "Nucleus patterns",
    purpose: "A dashboard tile: the frame, edit controls while rearranging, a scrolling body.",
    when: ["Custom dashboards."],
    demos: [{ id: "widget-card.modes", title: "Reading and rearranging" }],
    importLine: 'import { WidgetCard } from "@/components/dashboards/WidgetCard";',
  },
  {
    id: "kanban-card",
    name: "KanbanCardTile",
    group: "Nucleus patterns",
    purpose: "A board card that shows only the facts that are there.",
    when: ["Boards. The kind is an edge, not a tinted card."],
    demos: [{ id: "kanban-card.tile", title: "A card" }],
    importLine: 'import { KanbanCardTile } from "@/components/kanban/KanbanCardTile";',
  },
  {
    id: "tag-chip",
    name: "TagChip",
    group: "Nucleus patterns",
    purpose: "A record tag, coloured on its edge, linking to the records that carry it.",
    when: ["Tag lists on records."],
    demos: [{ id: "tag-chip.basic", title: "Three categories" }],
    importLine: 'import { TagChip } from "@/components/records/TagPicker";',
  },
  {
    id: "audit-diff",
    name: "AuditDiff",
    group: "Nucleus patterns",
    purpose: "What one change changed, field by field.",
    when: ["Audit log rows and record history."],
    demos: [{ id: "audit-diff.basic", title: "Changed, added, cleared" }],
    importLine: 'import { AuditDiff } from "@/components/audit/AuditDiff";',
  },
];
