/** Mocked API: version history, grid saves, alerts and public links. */

import type {
  DashboardLink,
  MetricWatch
} from "@/api/recordsAnalytics";
import { http, HttpResponse } from "msw";
import { anomaly, P, PUBLIC, ra, watch } from "./recordsAnalyticsFixtures";

export const versionAlertHandlers = [
  // ── versions ────────────────────────────────────────────────────────
  http.get(`${P}/api/records/:type/:id/versions`, ({ request }) => {
    const at = new URL(request.url).searchParams.get("at");
    if (at === "2001-01-01") return HttpResponse.json({ error: "not_found", message: "There is no version of this record that early." }, { status: 404 });
    return HttpResponse.json({ ...ra.versions, as_of: at ? 2 : null });
  }),
  http.post(`${P}/api/records/:type/:id/versions/restore`, async ({ request }) => {
    const body = (await request.json()) as { version: number; fields?: string[] };
    ra.restored.push(body);
    const target = ra.versions.versions[body.version - 1]!;
    const latest = ra.versions.versions[ra.versions.versions.length - 1]!;
    const fields = body.fields ?? ra.versions.fields.map((f) => f.name).filter((n) => target.state[n] !== latest.state[n]);
    const state = { ...latest.state, ...Object.fromEntries(fields.map((n) => [n, target.state[n]])) };
    ra.versions = {
      ...ra.versions,
      versions: [...ra.versions.versions, { id: `r${ra.versions.versions.length + 1}`, number: ra.versions.versions.length + 1,
        at: "2026-09-03T11:00:00Z", action: "RESTORE", actor: "Ada Administrator", actor_id: "u-1", message: "restored",
        changed: fields, restored_from: body.version, state }],
      current: ra.versions.versions.length + 1,
    };
    return HttpResponse.json({ restored: fields, version: body.version, message: `Restored ${fields.length} field${fields.length === 1 ? "" : "s"} from version ${body.version}.`, history: ra.versions });
  }),
  // ── grid save (the records bulk API's rows mode) ────────────────────
  http.post(`${P}/api/records/:type/bulk`, async ({ request }) => {
    // A clone: a selection-mode request falls through to the bulk handler in
    // handlers.ts, which needs the body unread.
    const body = (await request.clone().json()) as { rows?: { id: string; changes: Record<string, unknown> }[] };
    if (!body.rows) return undefined;
    ra.gridSaves.push(body.rows);
    const results = body.rows.map((row) =>
      row.changes.name === "REFUSE"
        ? { id: row.id, title: row.id, status: "failed", error: "validation_failed", message: "1 value refused.",
            problems: [{ field: "name", message: "That name is taken." }] }
        : { id: row.id, title: row.id, status: "applied", changed: Object.keys(row.changes), problems: [], updated_at: "2026-09-03T12:00:00Z" },
    );
    const failed = results.filter((r) => r.status === "failed");
    return HttpResponse.json({
      resource_type: "customer", requested: results.length, applied: results.length - failed.length, unchanged: 0,
      failed, results, message: failed.length ? `Updated ${results.length - failed.length}; ${failed.length} could not be updated.` : `Updated ${results.length} customers.`,
    });
  }),
  // ── alerts ──────────────────────────────────────────────────────────
  http.get(`${P}/api/alerts/catalogue`, () =>
    HttpResponse.json({
      datasets: [
        { key: "ticket", label: "Tickets", default_date: "created_at", dates: [{ name: "created_at", label: "Created" }],
          numbers: [{ name: "reopen_count", label: "Reopens" }],
          filters: [{ name: "priority", label: "Priority", kind: "enum", choices: ["LOW", "HIGH", "CRITICAL"] }] },
        { key: "order", label: "Orders", default_date: "placed_at", dates: [{ name: "placed_at", label: "Placed" }],
          numbers: [{ name: "total", label: "Total" }], filters: [] },
      ],
      measures: ["count", "sum", "avg"], granularities: ["hour", "day", "week"], methods: ["zscore", "seasonal"],
      sensitivities: [{ key: "low", threshold: 4 }, { key: "medium", threshold: 3 }, { key: "high", threshold: 2.2 }],
      directions: ["both", "up", "down"], channels: ["in_app", "email"], can_manage: true,
    }),
  ),
  http.post(`${P}/api/alerts/preview`, () =>
    HttpResponse.json({ points: [{ at: "2026-09-01T00:00:00+00:00", value: 3 }, { at: "2026-09-02T00:00:00+00:00", value: 30, expected: 3, upper: 8, lower: 0, unusual: true }], flagged: 1, threshold: 3 }),
  ),
  http.get(`${P}/api/alerts/watches`, () =>
    HttpResponse.json({ items: ra.watches, total: ra.watches.length, open_anomalies: 1, can_manage: true }),
  ),
  http.post(`${P}/api/alerts/watches`, async ({ request }) => {
    const body = (await request.json()) as Partial<MetricWatch>;
    const made = watch({ id: `w-${ra.watches.length + 1}`, name: String(body.name), ...body });
    ra.watches.push(made);
    return HttpResponse.json(made, { status: 201 });
  }),
  http.get(`${P}/api/alerts/watches/:id/chart`, ({ params }) => {
    const row = ra.watches.find((w) => w.id === params.id);
    if (!row) return HttpResponse.json({ error: "not_found", message: "That watch does not exist." }, { status: 404 });
    return HttpResponse.json({
      watch: row,
      points: [{ at: "2026-09-01T00:00:00+00:00", value: 4, expected: 4, upper: 8, lower: 0 }, { at: "2026-09-02T00:00:00+00:00", value: 40, expected: 4, upper: 8, lower: 0, unusual: true }],
      anomalies: ra.anomalies.filter((a) => a.watch_id === row.id),
    });
  }),
  http.post(`${P}/api/alerts/watches/:id/evaluate`, ({ params }) => {
    const row = ra.watches.find((w) => w.id === params.id)!;
    const made = anomaly({ id: `an-${ra.anomalies.length + 1}`, watch_id: row.id });
    ra.anomalies.unshift(made);
    row.last_status = "ANOMALY";
    return HttpResponse.json({ status: "ANOMALY", new: 1, anomalies: [made], watch: row });
  }),
  http.post(`${P}/api/alerts/watches/:id/silence`, async ({ params, request }) => {
    const row = ra.watches.find((w) => w.id === params.id)!;
    const body = (await request.json()) as { hours?: number; muted?: boolean; clear?: boolean };
    if (body.clear) Object.assign(row, { muted: false, snoozed_until: null });
    if (body.muted !== undefined) row.muted = body.muted;
    if (body.hours) row.snoozed_until = "2026-09-04T10:00:00Z";
    return HttpResponse.json(row);
  }),
  http.get(`${P}/api/alerts/watches/:id`, ({ params }) => HttpResponse.json(ra.watches.find((w) => w.id === params.id))),
  http.put(`${P}/api/alerts/watches/:id`, async ({ params, request }) => {
    const row = ra.watches.find((w) => w.id === params.id)!;
    Object.assign(row, await request.json());
    return HttpResponse.json(row);
  }),
  http.delete(`${P}/api/alerts/watches/:id`, ({ params }) => {
    ra.watches = ra.watches.filter((w) => w.id !== params.id);
    return HttpResponse.json({ id: params.id, deleted: true });
  }),
  http.get(`${P}/api/alerts/anomalies`, ({ request }) => {
    const url = new URL(request.url);
    const status = url.searchParams.get("status");
    const watchId = url.searchParams.get("watch_id");
    const items = ra.anomalies.filter((a) => (!status || a.status === status) && (!watchId || a.watch_id === watchId));
    return HttpResponse.json({ items, total: items.length, page: 1, page_size: 20 });
  }),
  http.post(`${P}/api/alerts/anomalies/:id/acknowledge`, ({ params }) => {
    const row = ra.anomalies.find((a) => a.id === params.id)!;
    row.status = "ACKNOWLEDGED";
    return HttpResponse.json(row);
  }),
  // ── public links ────────────────────────────────────────────────────
  http.get(`${P}/api/dashboards/:id/links`, ({ params }) =>
    HttpResponse.json({ items: ra.links, can_publish: true, dashboard: { id: String(params.id), name: "Board" } }),
  ),
  http.post(`${P}/api/dashboards/:id/links`, async ({ params, request }) => {
    const body = (await request.json()) as { label?: string; password?: string | null; allow_embed?: boolean };
    const made: DashboardLink = {
      ...ra.links[0]!, id: `l-${ra.links.length + 1}`, dashboard_id: String(params.id), token: `tok-new-${ra.links.length}`,
      path: `/share/dashboards/tok-new-${ra.links.length}`, label: body.label ?? null, has_password: Boolean(body.password),
      allow_embed: Boolean(body.allow_embed), allowed_origins: [], view_count: 0, last_viewed_at: null,
    };
    ra.links.unshift(made);
    return HttpResponse.json(made, { status: 201 });
  }),
  http.delete(`${P}/api/dashboards/:id/links/:linkId`, ({ params }) => {
    const row = ra.links.find((l) => l.id === params.linkId)!;
    row.status = "REVOKED";
    return HttpResponse.json(row);
  }),
  http.get(`${P}/public/dashboards/:token/view`, ({ params, request }) => {
    const token = String(params.token);
    if (token === "tok-gone") return HttpResponse.json({ error: "link_unavailable", message: "This link has expired.", details: { reason: "expired" } }, { status: 410 });
    if (token === "tok-missing") return HttpResponse.json({ error: "not_found", message: "This link does not exist." }, { status: 404 });
    if (token === "tok-locked" && request.headers.get("X-Share-Grant") !== "grant-ok") {
      return HttpResponse.json({ error: "unauthorized", message: "Protected", details: { reason: "password_required" } }, { status: 401 });
    }
    return HttpResponse.json(PUBLIC);
  }),
  http.get(`${P}/public/dashboards/:token`, () => HttpResponse.json({ name: "Investors", has_password: true, allow_embed: false, expires_at: null })),
  http.post(`${P}/public/dashboards/:token/unlock`, async ({ request }) => {
    const body = (await request.json()) as { password: string };
    if (body.password !== "opensesame") {
      return HttpResponse.json({ error: "unauthorized", message: "That password is not right.", details: { reason: "wrong_password" } }, { status: 401 });
    }
    return HttpResponse.json({ grant: "grant-ok", expires_in: 3600 });
  }),
];
