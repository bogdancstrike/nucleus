import { Button, Segmented } from "antd";
import { PlusOutlined } from "@ant-design/icons";
import { useState } from "react";

import type { KanbanCard, KanbanLane } from "@/api/kanban";
import { LaneColumn } from "@/components/kanban/LaneColumn";
import { useBoardDrag } from "@/components/kanban/useBoardDrag";
import { PageHeader } from "@/components/PageHeader";

const card = (id: string, lane: string, title: string, kind: KanbanCard["kind"], who: string | null, points: number | null): KanbanCard => ({
  id, board_id: "b", lane_id: lane, reference: `PLAT-${id.padStart(5, "0")}`, kind, title, description: null, parent_id: null, position: 0,
  priority: "NORMAL", story_points: points, assignee: { id: who, name: who, initials: who ? who.split(" ").map((w) => w[0]).join("") : null },
  labels: [], due_date: null, started_at: null, completed_at: null, checklist: [], checklist_done: 0, comment_count: 0, created_at: null, updated_at: null,
});
const lane = (id: string, name: string, limit: number | null, cards: KanbanCard[]): KanbanLane =>
  ({ id, name, position: 0, wip_limit: limit, is_done: id === "done", total: cards.length, over_limit: limit !== null && cards.length > limit, cards });

const START = [
  lane("todo", "To do", null, [card("41", "todo", "Save a chart from the builder", "STORY", "Mara Manager", 3), card("42", "todo", "Retire password sign-in", "TASK", null, 2)]),
  lane("doing", "In progress", 2, [card("38", "doing", "Export times out above 50 000 rows", "BUG", "Otto Operator", 5), card("39", "doing", "Dark mode for reports", "STORY", "Ada Administrator", 3)]),
  lane("review", "Review", 2, [card("36", "review", "Audit log CSV export", "TASK", "Lars Holm", 2)]),
  lane("done", "Done", null, [card("35", "done", "Share a report with colleagues", "STORY", "Ada Administrator", 3)]),
];

/** Moves a card, keeping each lane's count and over-limit flag right. */
function moved(lanes: KanbanLane[], id: string, to: string, index: number) {
  const moving = lanes.flatMap((l) => l.cards).find((c) => c.id === id);
  if (!moving) return lanes;
  return lanes.map((l) => {
    const cards = l.cards.filter((c) => c.id !== id);
    if (l.id === to) cards.splice(Math.min(index, cards.length), 0, { ...moving, lane_id: to });
    return { ...l, cards, total: cards.length, over_limit: l.wip_limit !== null && cards.length > l.wip_limit };
  });
}

export default function KanbanTemplate() {
  const [lanes, setLanes] = useState(START);
  const move = (id: string, to: string, index: number) => setLanes((before) => moved(before, id, to, index));
  const board = useBoardDrag({
    enabled: true,
    lanes: lanes.map((l) => l.id),
    items: (id) => lanes.find((l) => l.id === id)?.cards.map((c) => c.id) ?? [],
    onDrop: (id, _from, to) => move(id, to.lane, to.index),
    describe: (id) => lanes.flatMap((l) => l.cards).find((c) => c.id === id)?.title ?? "the card",
    laneName: (id) => lanes.find((l) => l.id === id)?.name ?? "the lane",
  });
  const addTo = (laneId: string, title: string) =>
    setLanes((before) => before.map((l) => (l.id === laneId ? { ...l, cards: [...l.cards, card(String(Date.now() % 100000), l.id, title, "TASK", null, null)], total: l.total + 1 } : l)));
  return (
    <div className="nx-ad">
      <PageHeader
        title={<>Platform <em>delivery</em></>}
        subtitle="Drag a card, or use its Move menu from the keyboard"
        actions={<><Segmented aria-label="View" options={["Board", "Queue", "Timeline"]} /><Button type="primary" icon={<PlusOutlined />}>New card</Button></>}
      />
      <div style={{ display: "grid", gridTemplateColumns: "repeat(auto-fit, minmax(220px, 1fr))", gap: 12, alignItems: "start" }}>
        {lanes.map((l) => (
          <LaneColumn key={l.id} lane={l} canEdit board={board} others={lanes.filter((o) => o.id !== l.id)} onOpenCard={() => undefined}
            onMove={(id, position) => move(id, l.id, position)} onMoveToLane={(id, to) => move(id, to, 0)}
            onAddCard={(title) => addTo(l.id, title)} onChange={() => undefined} onRemove={() => undefined} />
        ))}
      </div>
    </div>
  );
}
