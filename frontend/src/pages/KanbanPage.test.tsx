import { afterEach, describe, expect, it } from "vitest";

import type { KanbanLane } from "@/api/kanban";
import { withCardMoved } from "@/pages/KanbanPage";
import { resetKanban } from "@/test/handlers";

afterEach(() => resetKanban());

describe("the board's optimistic arithmetic", () => {
  /**
   * The smallest board the arithmetic needs.
   *
   * Typed as the function's own parameter rather than cast away: `as never`
   * silenced the shape but also silenced the *result*, so every assertion
   * below became `any` and would have kept passing if the function started
   * returning nonsense.
   */
  const board: { lanes: KanbanLane[] } = {
    lanes: [
      {
        id: "a",
        name: "A",
        position: 0,
        wip_limit: null,
        is_done: false,
        total: 2,
        over_limit: false,
        cards: [
          { id: "1", lane_id: "a", position: 0 },
          { id: "2", lane_id: "a", position: 1 },
        ],
      },
      {
        id: "b",
        name: "B",
        position: 1,
        wip_limit: null,
        is_done: false,
        total: 1,
        over_limit: false,
        cards: [{ id: "3", lane_id: "b", position: 0 }],
      },
    ] as unknown as KanbanLane[],
  };

  it("renumbers both lanes densely, exactly as the service does", () => {
    // The guess has to match the server or the refetch "corrects" it and the
    // correction looks like a bug in the drag.
    const next = withCardMoved(board, "1", "b", 0);
    const [a, b] = next.lanes;

    expect(a?.cards.map((card) => card.id)).toEqual(["2"]);
    expect(a?.cards.map((card) => card.position)).toEqual([0]);
    expect(b?.cards.map((card) => card.id)).toEqual(["1", "3"]);
    expect(b?.cards.map((card) => card.position)).toEqual([0, 1]);
  });

  it("moves the count with the card, so the header cannot disagree", () => {
    const next = withCardMoved(board, "1", "b", 0);
    expect(next.lanes[1]?.total).toBe(2);
  });

  it("reorders within one lane without changing its count", () => {
    const next = withCardMoved(board, "2", "a", 0);
    expect(next.lanes[0]?.cards.map((card) => card.id)).toEqual(["2", "1"]);
    expect(next.lanes[0]?.total).toBe(2);
  });

  it("leaves the board alone when the card is not on it", () => {
    expect(withCardMoved(board, "nope", "b", 0)).toBe(board);
  });

  it("clamps a position past the end rather than leaving a gap", () => {
    const next = withCardMoved(board, "1", "b", 99);
    expect(next.lanes[1]?.cards.map((card) => card.position)).toEqual([0, 1]);
  });
});
