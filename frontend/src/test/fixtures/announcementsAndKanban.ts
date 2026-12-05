/** Announcements and kanban boards, lanes and cards. */


/**
 * Announcements (§17).
 *
 * A live one, a critical one that asks to be acknowledged, and one that has
 * run out — so the noticeboard's own rules are all exercisable: the strip
 * counts only what is live, the acknowledge button appears once, and expired
 * notices are behind the history toggle.
 */
export const announcements: Record<string, unknown>[] = [];

export function seedAnnouncements(): void {
  announcements.length = 0;
  announcements.push(
    {
      id: "notice-1",
      title: "Scheduled maintenance this Sunday",
      body: "The platform will be read-only for up to two hours.",
      category: "MAINTENANCE",
      category_label: "Maintenance",
      severity: "WARNING",
      status: "PUBLISHED",
      is_live: true,
      is_expired: false,
      is_scheduled: false,
      is_pinned: true,
      publish_at: "2026-09-05T09:00:00Z",
      expires_at: "2026-09-20T09:00:00Z",
      audience_roles: [],
      requires_acknowledgement: false,
      link: "/settings/system",
      author: { id: "user-1", name: "Ada Administrator", initials: "AA" },
      created_at: "2026-09-05T09:00:00Z",
      updated_at: "2026-09-05T09:00:00Z",
      read_at: "2026-09-06T08:00:00Z",
      acknowledged_at: null,
    },
    {
      id: "notice-2",
      title: "Single sign-on is now required",
      body: "Password sign-in has been disabled.",
      category: "POLICY",
      category_label: "Policy",
      severity: "CRITICAL",
      status: "PUBLISHED",
      is_live: true,
      is_expired: false,
      is_scheduled: false,
      is_pinned: false,
      publish_at: "2026-09-04T09:00:00Z",
      expires_at: null,
      audience_roles: [],
      requires_acknowledgement: true,
      link: null,
      author: { id: "user-1", name: "Ada Administrator", initials: "AA" },
      created_at: "2026-09-04T09:00:00Z",
      updated_at: "2026-09-04T09:00:00Z",
      // Unread and unacknowledged: the two states the page has to act on.
      read_at: null,
      acknowledged_at: null,
    },
    {
      id: "notice-3",
      title: "Degraded search performance",
      body: "Global search was slow for ninety minutes.",
      category: "INCIDENT",
      category_label: "Incidents",
      severity: "WARNING",
      status: "PUBLISHED",
      is_live: false,
      is_expired: true,
      is_scheduled: false,
      is_pinned: false,
      publish_at: "2026-06-01T09:00:00Z",
      expires_at: "2026-06-08T09:00:00Z",
      audience_roles: [],
      requires_acknowledgement: false,
      link: null,
      author: { id: "user-1", name: "Ada Administrator", initials: "AA" },
      created_at: "2026-06-01T09:00:00Z",
      updated_at: "2026-06-01T09:00:00Z",
      read_at: "2026-06-02T09:00:00Z",
      acknowledged_at: null,
    },
  );
}

seedAnnouncements();

export function resetAnnouncements(): void {
  seedAnnouncements();
}

/** Counts over the *live* set only, which is what the strip filters. */
export function announcementCategories() {
  const live = announcements.filter((item) => item["is_live"]);
  const counted = new Map<string, number>();
  for (const item of live) {
    const key = String(item["category"]);
    counted.set(key, (counted.get(key) ?? 0) + 1);
  }
  return [
    ["RELEASE", "Releases"],
    ["MAINTENANCE", "Maintenance"],
    ["INCIDENT", "Incidents"],
    ["POLICY", "Policy"],
    ["NEWS", "News"],
  ].map(([key, label]) => ({ key, label, count: counted.get(String(key)) ?? 0 }));
}

/**
 * A kanban board (§18).
 *
 * One epic with a story under it, a task in another lane, and a lane that is
 * *over its limit* — so the board's own rules are all exercisable: the
 * warning, the hierarchy, the derived counts and a drop across lanes.
 */
export const kanbanBoards: Record<string, unknown>[] = [];

export const kanbanLanes: Record<string, unknown>[] = [];

export const kanbanCards: Record<string, unknown>[] = [];

export function card(overrides: Record<string, unknown>): Record<string, unknown> {
  return {
    board_id: "board-1",
    lane_id: "lane-1",
    kind: "TASK",
    description: null,
    parent_id: null,
    position: 0,
    priority: "NORMAL",
    story_points: null,
    assignee: { id: null, name: null, initials: null },
    labels: [],
    due_date: null,
    started_at: null,
    completed_at: null,
    checklist: [],
    checklist_done: 0,
    comment_count: 0,
    created_at: "2026-09-01T09:00:00Z",
    updated_at: "2026-09-05T09:00:00Z",
    ...overrides,
  };
}

export function seedKanban(): void {
  kanbanBoards.length = 0;
  kanbanLanes.length = 0;
  kanbanCards.length = 0;

  kanbanBoards.push(
    {
      id: "board-1", key: "PLAT", name: "Platform delivery",
      description: "Reviewed on Tuesdays.", scope: "PUBLIC", is_archived: false,
      owner: { id: "user-1", is_me: true }, lane_count: 3, card_count: 4,
      can_edit: true, created_at: "2026-08-01T09:00:00Z", updated_at: "2026-09-05T09:00:00Z",
    },
    {
      id: "board-2", key: "SUP", name: "Support improvements",
      description: null, scope: "PRIVATE", is_archived: false,
      owner: { id: "user-1", is_me: true }, lane_count: 3, card_count: 0,
      can_edit: true, created_at: "2026-07-01T09:00:00Z", updated_at: "2026-08-01T09:00:00Z",
    },
  );

  kanbanLanes.push(
    { id: "lane-1", name: "Backlog", position: 0, wip_limit: null, is_done: false },
    // A limit of one with two cards in it: the warning is the point of a limit.
    { id: "lane-2", name: "In progress", position: 1, wip_limit: 1, is_done: false },
    { id: "lane-3", name: "Done", position: 2, wip_limit: null, is_done: true },
  );

  kanbanCards.push(
    card({
      id: "card-1", reference: "PLAT-00001", kind: "EPIC",
      title: "Self-service reporting", lane_id: "lane-1", story_points: 8,
      labels: ["backend"],
    }),
    card({
      id: "card-2", reference: "PLAT-00002", kind: "STORY",
      title: "Save a chart from the builder", lane_id: "lane-2",
      parent_id: "card-1", position: 0, priority: "HIGH",
      assignee: { id: "user-2", name: "Mara Manager", initials: "MM" },
      checklist: [
        { text: "Reviewed", done: true },
        { text: "Tested", done: false },
      ],
      checklist_done: 1,
    }),
    card({
      id: "card-3", reference: "PLAT-00003", kind: "BUG",
      title: "Fix the edge case found in review", lane_id: "lane-2", position: 1,
      priority: "CRITICAL",
      // Two people have said something: the chip on the tile is often the
      // reason to open this card rather than the next (§18).
      comment_count: 2,
    }),
    card({
      id: "card-4", reference: "PLAT-00004", kind: "TASK",
      title: "Update the documentation", lane_id: "lane-3",
      completed_at: "2026-09-04T09:00:00Z",
    }),
  );
}

seedKanban();

export function resetKanban(): void {
  seedKanban();
}

/** The board as the server assembles it: lanes with their cards and counts. */
export function kanbanDetail(boardId: string, filters: URLSearchParams) {
  const board = kanbanBoards.find((item) => item["id"] === boardId) ?? kanbanBoards[0];
  const kind = filters.get("kind") ?? "";
  const label = filters.get("label") ?? "";
  const term = (filters.get("q") ?? "").toLowerCase();

  const matching = kanbanCards.filter(
    (item) =>
      item["board_id"] === board?.["id"] &&
      (!kind || item["kind"] === kind) &&
      (!label || (item["labels"] as string[]).includes(label)) &&
      (!term || String(item["title"]).toLowerCase().includes(term)),
  );

  return {
    board,
    lanes: kanbanLanes.map((lane) => {
      const held = matching.filter((item) => item["lane_id"] === lane["id"]);
      const limit = lane["wip_limit"] as number | null;
      return {
        ...lane,
        // The whole match, and the warning derived from it — both the server's.
        total: held.length,
        over_limit: limit !== null && held.length > limit,
        cards: held,
      };
    }),
    unplaced: [],
    labels: [...new Set(kanbanCards.flatMap((item) => item["labels"] as string[]))].sort(),
    kinds: [
      { key: "EPIC", children: ["STORY"] },
      { key: "STORY", children: ["TASK", "BUG"] },
      { key: "TASK", children: [] },
      { key: "BUG", children: [] },
    ],
    priorities: ["LOW", "NORMAL", "HIGH", "CRITICAL"],
    filters: { assignee_id: "", label, kind, q: filters.get("q") ?? "" },
  };
}
