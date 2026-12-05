/** Mocked API: portfolio health and contracts. */

import type {
  ContractStage,
  HealthModel
} from "@/api/recordsAnalytics";
import { http, HttpResponse } from "msw";
import { board, contract, entry, LABEL, P, PROB, ra, STAGES, summary } from "./recordsAnalyticsFixtures";

export const healthContractHandlers = [
  // ── health ──────────────────────────────────────────────────────────
  http.get(`${P}/api/customer-health`, ({ request }) => {
    const url = new URL(request.url);
    const band = url.searchParams.get("band");
    const all = [
      entry({ id: "cus-1", name: "Acme Logistics", score: 78, band: "HEALTHY", delta_30d: 6 }),
      entry({ id: "cus-2", name: "Brightpath Works", score: 31, band: "CRITICAL", previous_band: "AT_RISK", delta_30d: -22,
        band_changed_at: "2026-09-01T02:15:00Z" }),
      entry({ id: "cus-3", name: "Cobalt Group", score: 52, band: "AT_RISK", delta_30d: -3 }),
    ];
    const items = band ? all.filter((e) => e.band === band) : all;
    return HttpResponse.json({
      total: 3, average: 54,
      distribution: [{ band: "HEALTHY", label: "Healthy", count: 1 }, { band: "AT_RISK", label: "At risk", count: 1 }, { band: "CRITICAL", label: "Critical", count: 1 }],
      histogram: Array.from({ length: 10 }, (_, i) => ({ from: i * 10, to: i * 10 + 9, count: i === 3 || i === 5 || i === 7 ? 1 : 0 })),
      movers: { period: url.searchParams.get("period") === "7d" ? "7d" : "30d", up: [all[0]], down: [all[1], all[2]] },
      drops: [all[1]], items, matching: items.length, page: 1, page_size: 12, computed_at: "2026-09-03T02:15:00Z",
      thresholds: { healthy: 65, at_risk: 40 }, can_configure: true,
    });
  }),
  http.get(`${P}/api/customer-health/customers/:id`, ({ params }) =>
    HttpResponse.json({
      customer: { id: String(params.id), name: "Brightpath Works", code: "CUS-00002" },
      score: 31, band: "CRITICAL", band_label: "Critical", previous_band: "AT_RISK", band_changed_at: "2026-09-01T02:15:00Z",
      delta_7d: -4, delta_30d: -22, computed_at: "2026-09-03T02:15:00Z",
      components: [
        { key: "tickets", label: "Support tickets", score: 43, weight: 30, share: 30, contribution: 12.9,
          facts: [{ text: "3 open tickets", impact: -15 }, { text: "1 SLA breach in 90 days", impact: -12 }], inputs: {} },
        { key: "orders", label: "Orders", score: 18, weight: 30, share: 30, contribution: 5.4,
          facts: [{ text: "No orders yet", impact: -40 }], inputs: {} },
        { key: "usage", label: "Usage", score: 70, weight: 25, share: 25, contribution: 17.5,
          facts: [{ text: "8 of 10 devices online", impact: 12 }], inputs: {} },
        { key: "renewal", label: "Renewal", score: 0, weight: 15, share: 15, contribution: 0,
          facts: [{ text: "CTR-00002 churned", impact: -100 }], inputs: {} },
      ],
      trend: [{ day: "2026-09-01", score: 40, band: "AT_RISK", components: {} }, { day: "2026-09-02", score: 35, band: "CRITICAL", components: {} },
        { day: "2026-09-03", score: 31, band: "CRITICAL", components: {} }],
      thresholds: { healthy: 65, at_risk: 40 },
    }),
  ),
  http.get(`${P}/api/customer-health/model`, () => HttpResponse.json(ra.model)),
  http.put(`${P}/api/customer-health/model`, async ({ request }) => {
    const body = (await request.json()) as Partial<HealthModel>;
    ra.model = { ...ra.model, ...body, weights: { ...ra.model.weights, ...(body.weights ?? {}) } };
    return HttpResponse.json({ ...ra.model, recomputed: { customers: 3 } });
  }),
  http.post(`${P}/api/customer-health/recompute`, () => HttpResponse.json({ status: "SUCCEEDED", customers: 3, dropped: 1 })),
  // ── contracts ───────────────────────────────────────────────────────
  http.get(`${P}/api/contracts/board`, () => HttpResponse.json(board())),
  http.get(`${P}/api/contracts/forecast`, () =>
    HttpResponse.json({
      quarters: [
        { key: "2026-Q2", label: "Q2 2026", current: false, past: true, pipeline: 0, weighted: 80000, committed: 0, renewed: 80000, churned: 20000, at_risk: 0, count: 2 },
        { key: "2026-Q3", label: "Q3 2026", current: true, past: false, pipeline: 240000, weighted: 138000, committed: 0, renewed: 0, churned: 0, at_risk: 120000, count: 2 },
        { key: "2026-Q4", label: "Q4 2026", current: false, past: false, pipeline: 0, weighted: 0, committed: 0, renewed: 0, churned: 0, at_risk: 0, count: 0 },
      ],
      totals: { pipeline: 240000, weighted: 218000, committed: 0, renewed: 80000, churned: 20000, at_risk: 120000 },
    }),
  ),
  http.get(`${P}/api/contracts/calendar`, ({ request }) => {
    const month = new URL(request.url).searchParams.get("month") ?? "2026-09";
    return HttpResponse.json({
      month, from: `${month}-01`, to: `${month}-30`,
      events: [
        { day: `${month}-15`, kind: "END", contract: ra.contracts[0] },
        { day: `${month}-10`, kind: "NOTICE", contract: ra.contracts[1] },
      ],
    });
  }),
  http.get(`${P}/api/contracts`, () =>
    HttpResponse.json({ items: ra.contracts, total: ra.contracts.length, page: 1, page_size: 200, summary: summary(),
      stages: STAGES.map((key) => ({ key, label: LABEL[key] })), can_manage: true }),
  ),
  http.post(`${P}/api/contracts`, async ({ request }) => {
    const body = (await request.json()) as Record<string, unknown>;
    const made = contract({ id: `ctr-${ra.contracts.length + 1}`, reference: `CTR-0000${ra.contracts.length + 1}`, title: typeof body.title === "string" ? body.title : "New" });
    ra.contracts.push(made);
    return HttpResponse.json(made, { status: 201 });
  }),
  http.get(`${P}/api/contracts/:id/files`, ({ params }) =>
    HttpResponse.json({
      folder_id: params.id === "ctr-1" ? "fld-1" : null,
      items: params.id === "ctr-1" ? [{ id: "f-1", name: "signed.pdf", extension: "pdf", kind: "DOCUMENT", size_bytes: 20480, status: "READY", owner: "Ada Administrator", created_at: "2026-09-01T10:00:00Z" }] : [],
      can_upload: true,
    }),
  ),
  http.post(`${P}/api/contracts/:id/files`, () => HttpResponse.json({ folder_id: "fld-1" })),
  http.post(`${P}/api/contracts/:id/move`, async ({ params, request }) => {
    const body = (await request.json()) as { stage: ContractStage; before_id?: string | null };
    const row = ra.contracts.find((c) => c.id === params.id);
    if (!row) return HttpResponse.json({ error: "not_found", message: "No contract" }, { status: 404 });
    if (body.stage === ("CHURNED" as ContractStage) && params.id === "ctr-3") {
      return HttpResponse.json({ error: "forbidden", message: "nope", details: { missing: ["contracts.manage"] } }, { status: 403 });
    }
    Object.assign(row, { stage: body.stage, stage_label: LABEL[body.stage], probability: PROB[body.stage] });
    return HttpResponse.json(row);
  }),
  http.get(`${P}/api/contracts/:id`, ({ params }) => {
    const row = ra.contracts.find((c) => c.id === params.id);
    return row ? HttpResponse.json(row) : HttpResponse.json({ error: "not_found", message: "That contract does not exist." }, { status: 404 });
  }),
  http.put(`${P}/api/contracts/:id`, async ({ params, request }) => {
    const row = ra.contracts.find((c) => c.id === params.id)!;
    Object.assign(row, await request.json());
    return HttpResponse.json(row);
  }),
  http.delete(`${P}/api/contracts/:id`, ({ params }) => {
    ra.contracts = ra.contracts.filter((c) => c.id !== params.id);
    return HttpResponse.json({ id: params.id, deleted: true });
  }),
];
