import { useState } from "react";

import type { KanbanCard, KanbanLane } from "@/api/kanban";
import { LaneColumn } from "@/components/kanban/LaneColumn";
import { useBoardDrag } from "@/components/kanban/useBoardDrag";
import { PageHeader } from "@/components/PageHeader";

import { PreviewStage } from "./PreviewStage";

const card = (id: string, lane: string, title: string, kind: KanbanCard["kind"], who: string | null, points: number | null): KanbanCard => ({
  id, board_id: "b", lane_id: lane, reference: `PLAT-${id.padStart(5, "0")}`, kind, title, description: null, parent_id: null, position: 0,
  priority: "NORMAL", story_points: points, assignee: { id: who, name: who, initials: who ? who.split(" ").map((w) => w[0]).join("") : null },
  labels: [], due_date: null, started_at: null, completed_at: null, checklist: [], checklist_done: 0, comment_count: 0, created_at: null, updated_at: null,
});

const lane = (id: string, name: string, limit: number | null, cards: KanbanCard[]): KanbanLane => ({
  id, name, position: 0, wip_limit: limit, is_done: id === "done", total: cards.length, over_limit: limit !== null && cards.length > limit, cards,
});

const START = [
  lane("todo", "To do", null, [card("41", "todo", "Save a chart from the builder", "STORY", "Mara Manager", 3), card("42", "todo", "Retire password sign-in", "TASK", null, 2)]),
  lane("doing", "In progress", 2, [card("38", "doing", "Export times out above 50 000 rows", "BUG", "Otto Operator", 5)]),
  lane("done", "Done", null, [card("35", "done", "Share a report with colleagues", "STORY", "Ada Administrator", 3)]),
];

/** A kanban board: the real lanes and the real card tiles, with sample cards. */
export default function KanbanPreview() {
  const [lanes, setLanes] = useState(START);
  const move = (id: string, to: string, index: number) =>
    setLanes((before) => {
      const moving = before.flatMap((l) => l.cards).find((c) => c.id === id);
      if (!moving) return before;
      return before.map((l) => {
        const cards = l.cards.filter((c) => c.id !== id);
        if (l.id === to) cards.splice(Math.min(index, cards.length), 0, { ...moving, lane_id: to });
        return { ...l, cards, total: cards.length, over_limit: l.wip_limit !== null && cards.length > l.wip_limit };
      });
    });
  const board = useBoardDrag({
    enabled: true,
    lanes: lanes.map((l) => l.id),
    items: (id) => lanes.find((l) => l.id === id)?.cards.map((c) => c.id) ?? [],
    onDrop: (id, _from, to) => move(id, to.lane, to.index),
    describe: (id) => lanes.flatMap((l) => l.cards).find((c) => c.id === id)?.title ?? "the card",
    laneName: (id) => lanes.find((l) => l.id === id)?.name ?? "the lane",
  });
  return (
    <PreviewStage>
      <PageHeader title={<>Platform <em>delivery</em></>} subtitle="Board · 4 cards · In progress limit 2" />
      <div className="nx-ob-live-board">
      {lanes.map((l) => (
        <LaneColumn key={l.id} lane={l} canEdit board={board} others={lanes.filter((o) => o.id !== l.id)} onOpenCard={() => undefined}
          onMove={(id, position) => move(id, l.id, position)} onMoveToLane={(id, to) => move(id, to, 0)}
          onAddCard={(title) => setLanes((before) => before.map((x) => (x.id === l.id ? { ...x, cards: [...x.cards, card(String(Date.now() % 100000), l.id, title, "TASK", null, null)], total: x.total + 1 } : x)))}
          onChange={() => undefined} onRemove={() => undefined} />
      ))}
      </div>
    </PreviewStage>
  );
}
