/** Mocked API: timelines, sprints and recurrences. */

import type {
  Recurrence,
  Sprint
} from "@/api/planning";
import { http, HttpResponse } from "msw";
import { card, detail, P, planningState, record, rule, sprintOf } from "./planningFixtures";

export const planningRouteHandlers = [
  http.get(`${P}/api/work/timeline`, () => HttpResponse.json(planningState.timeline)),
  http.post(`${P}/api/tasks/:id/schedule`, async ({ request, params }) => {
    const body = (await record(request)) as { start_date: string; due_date: string; shift_dependants?: boolean };
    const breaks = params.id === "t-a" && body.due_date >= "2026-09-04" && !body.shift_dependants;
    return HttpResponse.json({
      id: params.id,
      start_date: body.start_date,
      due_date: body.due_date,
      updated_at: "2026-09-03T12:00:00Z",
      violations: breaks
        ? [{
            dependency_id: "d-1", side: "successor",
            predecessor: { id: "t-a", reference: "TSK-00001", title: "Design the schema", end: body.due_date },
            successor: { id: "t-b", reference: "TSK-00002", title: "Build the API", start: "2026-09-04" },
            overlap_days: 1,
          }]
        : [],
      shifted: body.shift_dependants ? [{ id: "t-b", reference: "TSK-00002", start_date: "2026-09-06", due_date: "2026-09-10", days: 2 }] : [],
    });
  }),
  http.post(`${P}/api/work/dependencies`, async ({ request }) => {
    const body = (await record(request)) as { predecessor_id: string; successor_id: string };
    if (body.predecessor_id === body.successor_id) {
      return HttpResponse.json({ error: "validation_error", message: "A task cannot wait on itself." }, { status: 400 });
    }
    return HttpResponse.json({ id: "d-new", ...body, kind: "FS", lag_days: 0, violated: body.successor_id === "t-a" }, { status: 201 });
  }),
  http.delete(`${P}/api/work/dependencies/:id`, async ({ request, params }) => {
    await record(request);
    return HttpResponse.json({ id: params.id, deleted: true });
  }),
  http.get(`${P}/api/work/sprints`, ({ request }) => {
    const state = new URL(request.url).searchParams.get("state");
    const items = state ? planningState.sprints.filter((item) => item.state === state) : planningState.sprints;
    return HttpResponse.json({ items, can_manage: true });
  }),
  http.post(`${P}/api/work/sprints`, async ({ request }) => {
    const body = (await record(request)) as Partial<Sprint>;
    const made = sprintOf({ id: `sp-${planningState.sprints.length + 1}`, name: body.name || "Sprint 7", goal: body.goal ?? null });
    planningState.sprints.push(made);
    planningState.scope[made.id] = [];
    return HttpResponse.json(made, { status: 201 });
  }),
  http.get(`${P}/api/work/sprints/:id`, ({ params }) => {
    const found = detail(String(params.id));
    return found ? HttpResponse.json(found) : HttpResponse.json({ error: "not_found", message: "No sprint" }, { status: 404 });
  }),
  http.put(`${P}/api/work/sprints/:id`, async ({ request, params }) => {
    const body = (await record(request)) as Partial<Sprint>;
    const sprint = planningState.sprints.find((item) => item.id === params.id)!;
    Object.assign(sprint, body);
    return HttpResponse.json(sprint);
  }),
  http.delete(`${P}/api/work/sprints/:id`, async ({ request, params }) => {
    await record(request);
    planningState.sprints = planningState.sprints.filter((item) => item.id !== params.id);
    return HttpResponse.json({ id: params.id, released: 0 });
  }),
  http.post(`${P}/api/work/sprints/:id/start`, async ({ request, params }) => {
    await record(request);
    const sprint = planningState.sprints.find((item) => item.id === params.id)!;
    if (planningState.sprints.some((item) => item.state === "ACTIVE")) {
      return HttpResponse.json({ error: "conflict", message: "Another sprint is still running." }, { status: 409 });
    }
    sprint.state = "ACTIVE";
    return HttpResponse.json(sprint);
  }),
  http.post(`${P}/api/work/sprints/:id/complete`, async ({ request, params }) => {
    await record(request);
    const sprint = planningState.sprints.find((item) => item.id === params.id)!;
    sprint.state = "COMPLETED";
    return HttpResponse.json({
      ...sprint,
      report: {
        committed_points: 8, completed_points: 3, completed: ["TSK-00101"], carried_over: ["TSK-00102"],
        carried_to: { id: "sp-next", name: "PRJ-0001 Sprint 6" }, added_after_start: [], total_tasks: 2, done_tasks: 1,
      },
    });
  }),
  http.get(`${P}/api/work/velocity`, () =>
    HttpResponse.json({
      items: [
        { id: "sp-3", name: "PRJ-0001 Sprint 3", end_date: "2026-08-17", committed: 20, completed: 16 },
        { id: "sp-done", name: "PRJ-0001 Sprint 4", end_date: "2026-08-31", committed: 21, completed: 18 },
      ],
      average: 17,
    }),
  ),
  http.get(`${P}/api/work/backlog`, ({ request }) => {
    const q = (new URL(request.url).searchParams.get("q") ?? "").toLowerCase();
    const items = planningState.backlog.filter((item) => item.title.toLowerCase().includes(q));
    return HttpResponse.json({ items, total: items.length, total_points: 3, can_manage: true });
  }),
  http.post(`${P}/api/work/backlog/place`, async ({ request }) => {
    const body = (await record(request)) as { task_id: string; sprint_id: string | null };
    const all = [...planningState.backlog, ...Object.values(planningState.scope).flat()];
    const moved = all.find((item) => item.id === body.task_id)!;
    planningState.backlog = planningState.backlog.filter((item) => item.id !== body.task_id);
    for (const key of Object.keys(planningState.scope)) {
      planningState.scope[key] = planningState.scope[key]!.filter((item) => item.id !== body.task_id);
    }
    const placed = { ...moved, sprint_id: body.sprint_id };
    if (body.sprint_id) planningState.scope[body.sprint_id] = [...(planningState.scope[body.sprint_id] ?? []), placed];
    else planningState.backlog.push(placed);
    return HttpResponse.json(placed);
  }),
  http.get(`${P}/api/work/epics`, () =>
    HttpResponse.json({
      items: [{ ...card({ id: "epic-1", reference: "TSK-00900", title: "Billing", kind: "EPIC" }), children: 4, children_done: 1, points: 13 }],
    }),
  ),
  http.get(`${P}/api/work/lanes`, () => HttpResponse.json({ items: planningState.lanes, can_manage: true })),
  http.put(`${P}/api/work/lanes`, async ({ request }) => {
    const body = (await record(request)) as { limits: Record<string, number | null> };
    planningState.lanes = planningState.lanes.map((lane) =>
      lane.status in body.limits ? { ...lane, wip_limit: body.limits[lane.status] ?? null } : lane,
    );
    return HttpResponse.json({ items: planningState.lanes, can_manage: true });
  }),
  http.get(`${P}/api/work/templates`, () => HttpResponse.json({ items: planningState.templates, can_manage: true })),
  http.post(`${P}/api/work/templates/:id/use`, async ({ request }) => {
    const body = (await record(request)) as { title?: string };
    return HttpResponse.json({ id: "t-new", title: body.title ?? "Triage: " }, { status: 201 });
  }),
  http.get(`${P}/api/tasks/:id/planning`, ({ params }) => HttpResponse.json({ ...planningState.planning, id: params.id })),
  http.post(`${P}/api/tasks/:id/watchers`, async ({ request }) => {
    await record(request);
    planningState.planning.watching = true;
    return HttpResponse.json({ watching: true, watchers: 2 });
  }),
  http.delete(`${P}/api/tasks/:id/watchers`, async ({ request }) => {
    await record(request);
    planningState.planning.watching = false;
    return HttpResponse.json({ watching: false, watchers: 1 });
  }),
  http.put(`${P}/api/tasks/:id/recurrence`, async ({ request }) => {
    const body = (await record(request)) as Partial<Recurrence>;
    planningState.planning.recurrence = rule(body);
    return HttpResponse.json({ recurrence: planningState.planning.recurrence });
  }),
  http.delete(`${P}/api/tasks/:id/recurrence`, async ({ request }) => {
    await record(request);
    planningState.planning.recurrence = null;
    return HttpResponse.json({ recurrence: null });
  }),
  http.post(`${P}/api/tasks/:id/save-as-template`, async ({ request }) => {
    const body = (await record(request)) as { name: string };
    return HttpResponse.json({ ...planningState.templates[0], id: "tpl-2", name: body.name }, { status: 201 });
  }),
  http.post(`${P}/api/tasks/:id/place`, async ({ request, params }) => {
    const body = (await record(request)) as { status: string };
    for (const key of Object.keys(planningState.scope)) {
      planningState.scope[key] = planningState.scope[key]!.map((item) => (item.id === params.id ? { ...item, status: body.status } : item));
    }
    return HttpResponse.json({ id: params.id, status: body.status, board_position: 1, updated_at: "2026-09-03T12:00:00Z" });
  }),
  http.post(`${P}/api/work/scheduler/run`, () => HttpResponse.json({ ran_at: "2026-09-03T12:00:00Z", results: {} })),
];
