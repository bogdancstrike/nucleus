/** Mocked API: automations and kanban boards. */

import { canvasCatalogueExtras } from "@/test/handlers/workflows";
import { http, HttpResponse } from "msw";
import { card, kanbanBoards, kanbanCards, kanbanDetail, kanbanLanes } from "../../fixtures/announcementsAndKanban";
import { automation, automationRules, automationRun } from "../../fixtures/automationsAndCalendar";
import { echo } from "../../fixtures/session";

export const automationKanbanHandlers = [
  http.get("/platform/api/automations/catalog", ({ request }) =>
    echo(request, {
      resources: [
        { key: "task", label: "Tasks", path: "/tasks" },
        { key: "ticket", label: "Tickets", path: "/tickets" },
      ],
      roles: [
        { code: "ADMINISTRATOR", name: "Administrator" },
        { code: "MANAGER", name: "Manager" },
      ],
      actions: [
        {
          kind: "NOTIFY", label: "Notify people",
          description: "An in-app notification.", needs: ["recipients"],
        },
        {
          kind: "EMAIL", label: "Send an email",
          description: "Queued into the mailbox.", needs: ["recipients"],
        },
        { kind: "TASK", label: "Raise a task", description: "In the normal queue.", needs: [] },
        {
          kind: "WEBHOOK", label: "Call a webhook",
          description: "One POST.", needs: ["url"],
        },
      ],
      severities: ["INFO", "WARNING", "CRITICAL"],
      priorities: ["LOW", "NORMAL", "HIGH", "CRITICAL"],
      limits: { max_matches: 500, max_fires: 50, max_rules: 200 },
      ...canvasCatalogueExtras,
    }),
  ),
  http.get("/platform/api/automations/rules", ({ request }) => {
    const state = new URL(request.url).searchParams.get("state") ?? "";
    const items = automationRules.filter((item) =>
      state === "ENABLED" ? item["enabled"] : state === "PAUSED" ? !item["enabled"] : true,
    );
    return echo(request, {
      items,
      total: items.length,
      counts: {
        total: automationRules.length,
        enabled: automationRules.filter((item) => item["enabled"]).length,
        fires: 15,
      },
      can_manage: true,
    });
  }),
  http.post("/platform/api/automations/rules", async ({ request }) => {
    const body = (await request.json()) as Record<string, unknown>;
    const created = automation({
      ...body,
      id: `rule-${automationRules.length + 1}`,
      trigger_count: 0,
      last_triggered_at: null,
    });
    automationRules.push(created);
    return HttpResponse.json(created, { status: 201 });
  }),
  http.get("/platform/api/automations/rules/:id", ({ params, request }) => {
    const rule = automationRules.find((item) => item["id"] === String(params["id"]));
    if (!rule) return HttpResponse.json({ message: "not found" }, { status: 404 });
    return echo(request, {
      ...rule,
      runs: [automationRun(String(params["id"]), false)],
      cooling_down:
        rule["cooldown_minutes"] === 0
          ? []
          : [
              {
                record_id: "task-2",
                record: "TSK-00002 Chase the invoice",
                last_fired_at: "2026-09-08T08:30:00Z",
                until: "2026-09-08T09:30:00Z",
                fire_count: 2,
              },
            ],
    });
  }),
  http.put("/platform/api/automations/rules/:id", async ({ params, request }) => {
    const body = (await request.json()) as Record<string, unknown>;
    const rule = automationRules.find((item) => item["id"] === String(params["id"]));
    if (!rule) return HttpResponse.json({ message: "not found" }, { status: 404 });
    Object.assign(rule, body);
    return echo(request, rule);
  }),
  http.delete("/platform/api/automations/rules/:id", ({ params, request }) => {
    const at = automationRules.findIndex((item) => item["id"] === String(params["id"]));
    if (at >= 0) automationRules.splice(at, 1);
    return echo(request, { deleted: true, id: String(params["id"]) });
  }),
  http.post("/platform/api/automations/rules/:id/run", async ({ params, request }) => {
    const body = (await request.json()) as { dry_run?: boolean };
    return echo(request, automationRun(String(params["id"]), body.dry_run !== false));
  }),
  http.get("/platform/api/automations/rules/:id/runs", ({ params, request }) =>
    echo(request, { items: [automationRun(String(params["id"]), false)], total: 1 }),
  ),
  http.get("/platform/api/kanban/boards", ({ request }) =>
    echo(request, {
      items: kanbanBoards,
      total: kanbanBoards.length,
      can_create: true,
      kinds: [
        { key: "EPIC", children: ["STORY"] },
        { key: "STORY", children: ["TASK", "BUG"] },
        { key: "TASK", children: [] },
        { key: "BUG", children: [] },
      ],
      priorities: ["LOW", "NORMAL", "HIGH", "CRITICAL"],
    }),
  ),
  http.post("/platform/api/kanban/boards", async ({ request }) => {
    const body = (await request.json()) as Record<string, unknown>;
    const created = {
      ...kanbanBoards[0],
      ...body,
      id: `board-${kanbanBoards.length + 1}`,
      key: "NEW",
      lane_count: 5,
      card_count: 0,
    };
    kanbanBoards.push(created);
    return HttpResponse.json(created, { status: 201 });
  }),
  http.get("/platform/api/kanban/boards/:id", ({ params, request }) =>
    echo(request, kanbanDetail(String(params["id"]), new URL(request.url).searchParams)),
  ),
  http.post("/platform/api/kanban/boards/:id/cards", async ({ params, request }) => {
    const body = (await request.json()) as Record<string, unknown>;
    const created = card({
      ...body,
      id: `card-${kanbanCards.length + 1}`,
      reference: `PLAT-0000${kanbanCards.length + 1}`,
      board_id: String(params["id"]),
    });
    kanbanCards.push(created);
    return HttpResponse.json(created, { status: 201 });
  }),
  http.post("/platform/api/kanban/cards/:id/move", async ({ params, request }) => {
    const body = (await request.json()) as { lane_id: string; position: number };
    const moving = kanbanCards.find((item) => item["id"] === params["id"]);
    if (!moving) return new HttpResponse(null, { status: 404 });
    moving["lane_id"] = body.lane_id;
    moving["position"] = body.position;
    // The completion follows the lane, as the service does it: a board whose
    // `completed_at` disagreed with its columns would report a different
    // number from the one on screen.
    const lane = kanbanLanes.find((item) => item["id"] === body.lane_id);
    moving["completed_at"] = lane?.["is_done"] ? "2026-09-08T09:00:00Z" : null;
    return echo(request, moving);
  }),
  http.get("/platform/api/kanban/cards/:id", ({ params, request }) => {
    const found = kanbanCards.find((item) => item["id"] === params["id"]);
    if (!found) return new HttpResponse(null, { status: 404 });
    const parent = kanbanCards.find((item) => item["id"] === found["parent_id"]);
    return echo(request, {
      ...found,
      board: kanbanBoards[0],
      lanes: kanbanLanes.map((lane) => ({
        id: lane["id"],
        name: lane["name"],
        is_done: lane["is_done"],
      })),
      parent: parent ?? null,
      children: kanbanCards.filter((item) => item["parent_id"] === found["id"]),
      // The server's hierarchy rule, so the picker cannot offer a pairing the
      // write would refuse.
      parent_options:
        found["kind"] === "STORY"
          ? kanbanCards.filter((item) => item["kind"] === "EPIC")
          : found["kind"] === "TASK" || found["kind"] === "BUG"
            ? kanbanCards.filter((item) => item["kind"] === "STORY")
            : [],
      can_edit: true,
    });
  }),
  http.put("/platform/api/kanban/cards/:id", async ({ params, request }) => {
    const body = (await request.json()) as Record<string, unknown>;
    const found = kanbanCards.find((item) => item["id"] === params["id"]);
    if (!found) return new HttpResponse(null, { status: 404 });
    Object.assign(found, body);
    if (Array.isArray(body["checklist"])) {
      found["checklist_done"] = (body["checklist"] as { done: boolean }[]).filter(
        (item) => item.done,
      ).length;
    }
    return echo(request, found);
  }),
  http.delete("/platform/api/kanban/cards/:id", ({ params, request }) => {
    const index = kanbanCards.findIndex((item) => item["id"] === params["id"]);
    if (index >= 0) kanbanCards.splice(index, 1);
    return echo(request, { id: params["id"], deleted: true, reparented: 0 });
  }),
  http.post("/platform/api/kanban/boards/:id/lanes", async ({ request }) => {
    const body = (await request.json()) as Record<string, unknown>;
    const created = {
      id: `lane-${kanbanLanes.length + 1}`,
      name: body["name"],
      position: kanbanLanes.length,
      wip_limit: null,
      is_done: false,
    };
    kanbanLanes.push(created);
    return HttpResponse.json(created, { status: 201 });
  }),
  http.put("/platform/api/kanban/lanes/:id", async ({ params, request }) => {
    const body = (await request.json()) as Record<string, unknown>;
    const found = kanbanLanes.find((item) => item["id"] === params["id"]);
    if (!found) return new HttpResponse(null, { status: 404 });
    Object.assign(found, body);
    return echo(request, found);
  }),
  http.delete("/platform/api/kanban/lanes/:id", ({ params, request }) => {
    const index = kanbanLanes.findIndex((item) => item["id"] === params["id"]);
    if (index < 0) return new HttpResponse(null, { status: 404 });
    const destination = kanbanLanes[index === 0 ? 1 : index - 1];
    const moved = kanbanCards.filter((item) => item["lane_id"] === params["id"]);
    for (const item of moved) item["lane_id"] = destination?.["id"];
    kanbanLanes.splice(index, 1);
    return echo(request, {
      id: params["id"],
      deleted: true,
      moved: moved.length,
      moved_to: { id: destination?.["id"], name: destination?.["name"] },
    });
  }),
];
