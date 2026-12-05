/** Mocked API: SLA targets and forms. */

import type { FormDetail } from "@/api/forms";
import { http, HttpResponse } from "msw";
import { at, body, record, state, TARGETS } from "./decisionsFixtures";

export const slaFormHandlers = [
  // ── SLA ──
  http.get("/platform/api/sla/catalogue", () => HttpResponse.json({
    priorities: ["LOW", "NORMAL", "HIGH", "CRITICAL"], categories: ["SUPPORT", "BUG", "BILLING"], channels: ["EMAIL", "PORTAL"],
    segments: ["SMB", "ENTERPRISE", "STRATEGIC"], statuses: ["OPEN", "WAITING_CUSTOMER", "RESOLVED"], actions: ["NOTIFY", "ASSIGN", "RAISE_PRIORITY"],
    notify_targets: ["assignee", "manager", "user"], days: ["mon"], timezones: ["UTC", "Europe/Berlin"],
    customers: [{ id: "cus-1", name: "Acme", segment: "STRATEGIC" }], can_manage: true,
  })),
  http.get("/platform/api/sla/policies", () => HttpResponse.json({ items: state.policies, calendars: state.calendars, uncovered_open: 2, can_manage: true })),
  http.post("/platform/api/sla/policies", async ({ request }) => {
    const payload = await body(request);
    record("POST", "policies", payload);
    return HttpResponse.json({ ...state.policies[1], ...payload, id: "pol-new" }, { status: 201 });
  }),
  http.put("/platform/api/sla/policies/order", async ({ request }) => {
    const payload = await body(request);
    record("PUT", "order", payload);
    const ids = payload["ids"] as string[];
    state.policies = ids.map((id) => state.policies.find((p) => p.id === id)!);
    return HttpResponse.json({ items: state.policies, calendars: state.calendars, uncovered_open: 2, can_manage: true });
  }),
  http.put("/platform/api/sla/policies/:id", async ({ request, params }) => {
    const payload = await body(request);
    record("PUT", `policies/${String(params["id"])}`, payload);
    const policy = state.policies.find((p) => p.id === params["id"])!;
    Object.assign(policy, payload);
    return HttpResponse.json(policy);
  }),
  http.delete("/platform/api/sla/policies/:id", ({ params }) => {
    record("DELETE", `policies/${String(params["id"])}`, null);
    state.policies = state.policies.filter((p) => p.id !== params["id"]);
    return HttpResponse.json({ removed: true });
  }),
  http.post("/platform/api/sla/calendars", async ({ request }) => {
    const payload = await body(request);
    record("POST", "calendars", payload);
    return HttpResponse.json({ ...state.calendars[0], ...payload, id: "cal-new" }, { status: 201 });
  }),
  http.put("/platform/api/sla/calendars/:id", async ({ request, params }) => {
    const payload = await body(request);
    record("PUT", `calendars/${String(params["id"])}`, payload);
    return HttpResponse.json({ ...state.calendars[0], ...payload });
  }),
  http.delete("/platform/api/sla/calendars/:id", ({ params }) => {
    record("DELETE", `calendars/${String(params["id"])}`, null);
    return HttpResponse.json({ removed: true });
  }),
  http.post("/platform/api/sla/apply", () => {
    record("POST", "apply", null);
    return HttpResponse.json({ tickets: 600, covered: 590, escalations: { fired: 3 } });
  }),
  http.get("/platform/api/sla/tickets/:id", ({ params }) => params["id"] !== "ticket-sla" ? HttpResponse.json({
    ticket_id: params["id"], policy: null, calendar: null, priority: "NORMAL", targets: {}, first_response: null, resolution: null,
    paused: false, paused_since: null, paused_minutes: 0, pause_statuses: [], percent_elapsed: null, in_business_hours: true,
    escalations: [], computed_at: at,
  }) : HttpResponse.json({
    ticket_id: params["id"], policy: { id: "pol-1", name: "Strategic accounts", description: "" },
    calendar: { id: "cal-1", name: "Berlin office hours", timezone: "Europe/Berlin" }, priority: "CRITICAL",
    targets: { first_response: 15, resolution: 240 },
    first_response: { due_at: at, met: true, breached: false, done_at: at, business_minutes_left: null },
    resolution: { due_at: "2026-11-12T14:00:00Z", met: false, breached: false, done_at: null, business_minutes_left: 95 },
    paused: false, paused_since: null, paused_minutes: 30, pause_statuses: ["WAITING_CUSTOMER"], percent_elapsed: 60.5,
    in_business_hours: true, escalations: [{ at_percent: 50, action: "NOTIFY", target: "assignee", fired: true }, { at_percent: 150, action: "RAISE_PRIORITY", fired: false }],
    computed_at: at,
  })),
  // ── forms ──
  http.get("/platform/api/forms", () => HttpResponse.json({
    items: state.forms.map(({ fields: _f, settings: _s, targets: _t, can_manage: _c, ...rest }) => rest),
    targets: TARGETS, field_types: ["text", "email"], can_manage: true,
  })),
  http.post("/platform/api/forms", async ({ request }) => {
    const payload = await body(request);
    record("POST", "forms", payload);
    const created = { ...state.forms[0]!, ...(payload as Partial<FormDetail>), id: "form-new", submission_count: 0 };
    state.forms.push(created);
    return HttpResponse.json(created, { status: 201 });
  }),
  http.get("/platform/api/forms/:id", ({ params }) => {
    const form = state.forms.find((f) => f.id === params["id"]);
    return form ? HttpResponse.json(form) : HttpResponse.json({ error: "not_found", message: "That form does not exist." }, { status: 404 });
  }),
  http.put("/platform/api/forms/:id", async ({ request, params }) => {
    const payload = await body(request);
    record("PUT", `forms/${String(params["id"])}`, payload);
    const form = state.forms.find((f) => f.id === params["id"])!;
    Object.assign(form, payload, { settings: { ...form.settings, ...(payload["settings"] as object) } });
    return HttpResponse.json(form);
  }),
  http.delete("/platform/api/forms/:id", ({ params }) => {
    record("DELETE", `forms/${String(params["id"])}`, null);
    return HttpResponse.json({ removed: true });
  }),
  http.get("/platform/api/forms/:id/submissions", ({ request }) => {
    const status = new URL(request.url).searchParams.get("status");
    const items = state.submissions.filter((s) => !status || s.status === status);
    return HttpResponse.json({ items, total: items.length, page: 1, page_size: 25, counts: { CONVERTED: 1, FAILED: 1 } });
  }),
  http.post("/platform/api/forms/:id/submissions/:sid/retry", ({ params }) => {
    record("POST", `retry/${String(params["sid"])}`, null);
    const item = state.submissions.find((s) => s.id === params["sid"])!;
    item.status = "CONVERTED";
    return HttpResponse.json(item);
  }),
  http.get("/platform/public/forms/:slug", ({ params }) => {
    const form = state.forms.find((f) => f.slug === params["slug"]);
    if (!form) return HttpResponse.json({ error: "not_found", message: "This form does not exist." }, { status: 404 });
    return HttpResponse.json({
      name: form.name, slug: form.slug, description: form.description, status: form.status, open: form.status === "PUBLISHED",
      fields: form.fields, submit_label: form.settings.submit_label, visibility: "PUBLIC",
      challenge: { question: "What is 3 + 4?", token: "tok" }, honeypot: "website",
    });
  }),
  http.post("/platform/public/forms/:slug/submit", async ({ request }) => {
    const payload = await body(request);
    record("POST", "public-submit", payload);
    if (payload["captcha_answer"] !== "7") {
      return HttpResponse.json({ error: "validation_error", message: "That answer is not right — try again.", details: { field: "captcha" } }, { status: 400 });
    }
    return HttpResponse.json({ ok: true, message: "Thanks!", reference: "SUB-00003" }, { status: 201 });
  }),
];
