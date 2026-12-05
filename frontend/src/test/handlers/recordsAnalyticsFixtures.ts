/** Contracts, portfolio health, metric watches and anomalies, version history and public dashboards behind the records-analytics handlers. */

import type {
  Anomaly,
  ContractCard,
  ContractDetail,
  ContractStage,
  DashboardLink,
  HealthModel,
  MetricWatch,
  PortfolioEntry,
  PublicDashboard,
  VersionHistory,
} from "@/api/recordsAnalytics";

export const P = "/platform";

export const STAGES: ContractStage[] = ["UPCOMING", "NEGOTIATION", "COMMITTED", "RENEWED", "CHURNED"];

export const LABEL: Record<ContractStage, string> = {
  UPCOMING: "Upcoming", NEGOTIATION: "In negotiation", COMMITTED: "Committed", RENEWED: "Renewed", CHURNED: "Churned",
};

export const PROB: Record<ContractStage, number> = { UPCOMING: 50, NEGOTIATION: 65, COMMITTED: 90, RENEWED: 100, CHURNED: 0 };

export function contract(partial: Partial<ContractDetail> & { id: string; reference: string }): ContractDetail {
  return {
    title: `${partial.reference} subscription`,
    customer: { id: "cus-1", name: "Acme Logistics", code: "CUS-00001" },
    owner: { id: "u-1", name: "Ada Administrator" },
    value: 120000, weighted: 60000, currency: "EUR",
    start_date: "2026-01-01", end_date: "2026-12-31", days_to_end: 48,
    stage: "UPCOMING", stage_label: "Upcoming", probability: 50, rank: 1024, auto_renew: false,
    health_band: "HEALTHY", health_score: 72, at_risk: false, updated_at: "2026-09-01T10:00:00Z",
    term_months: 12, billing: "ANNUAL", notice_days: 60, notice_by: "2026-11-01", terms: "Annual terms", notes: null,
    churn_reason: null, stage_changed_at: "2026-08-01T10:00:00Z", closed_at: null, folder_id: null,
    created_at: "2025-12-15T10:00:00Z", can_edit: true,
    ...partial,
  };
}

export function entry(partial: Partial<PortfolioEntry> & { id: string; name: string }): PortfolioEntry {
  return {
    code: "CUS-1", segment: "SMB", score: 50, band: "AT_RISK", previous_band: null,
    delta_7d: 0, delta_30d: 0, lifetime_value: 25000, band_changed_at: null, ...partial,
  };
}

export const MODEL: HealthModel = {
  id: "m-1", name: "Default",
  weights: { tickets: 30, orders: 30, usage: 25, renewal: 15 },
  thresholds: {
    bands: { healthy: 65, at_risk: 40 }, tickets: { open: 5, escalated: 15, breached: 12 },
    orders: { recency_days: 180, window_days: 90 }, usage: { contact_days: 120 }, renewal: { window_days: 120 },
  },
  signals: [
    { key: "tickets", label: "Support tickets" }, { key: "orders", label: "Orders" },
    { key: "usage", label: "Usage" }, { key: "renewal", label: "Renewal" },
  ],
  bands: [{ key: "HEALTHY", label: "Healthy" }, { key: "AT_RISK", label: "At risk" }, { key: "CRITICAL", label: "Critical" }],
  updated_at: "2026-09-01T10:00:00Z",
  can_configure: true,
};

export function watch(partial: Partial<MetricWatch> & { id: string; name: string }): MetricWatch {
  return {
    description: null, dataset: "ticket", measure: "count", measure_field: null, date_field: null, filters: {},
    granularity: "day", method: "zscore", sensitivity: "medium", threshold: null, direction: "both", window: 14,
    channels: ["in_app"], recipient_ids: [], enabled: true, muted: false, snoozed_until: null,
    owner: { id: "u-1", name: "Ada Administrator" }, last_evaluated_at: "2026-09-03T09:00:00Z", last_status: "OK",
    last_value: 4, last_error: null, threshold_effective: 3, can_edit: true, open_anomalies: 0,
    last_anomaly_at: null, sparkline: [3, 4, 5, 4, 3, 5, 4], ...partial,
  };
}

export function anomaly(partial: Partial<Anomaly> & { id: string; watch_id: string }): Anomaly {
  return {
    watch_name: "New tickets per day", bucket_at: "2026-09-02T00:00:00+00:00", value: 40, expected: 4, stddev: 1.5,
    zscore: 24, direction: "up", severity: "CRITICAL", status: "OPEN", notified: true, suppressed_reason: null,
    acknowledged_at: null, created_at: "2026-09-02T01:00:00Z",
    series: [{ at: "2026-09-01T00:00:00+00:00", value: 4 }, { at: "2026-09-02T00:00:00+00:00", value: 40 }],
    granularity: "day", ...partial,
  };
}

export interface State {
  contracts: ContractDetail[];
  model: HealthModel;
  watches: MetricWatch[];
  anomalies: Anomaly[];
  links: DashboardLink[];
  versions: VersionHistory;
  restored: { version: number; fields?: string[] }[];
  gridSaves: { id: string; changes: Record<string, unknown> }[][];
}

export function versions(): VersionHistory {
  const base = { title: "Probe task", priority: "LOW", progress: 10, assignee_id: "u-1" };
  return {
    resource_type: "task", record_id: "tsk-1", title: "Probe task",
    fields: [
      { name: "title", label: "Title", kind: "text", references: "" },
      { name: "priority", label: "Priority", kind: "enum", references: "" },
      { name: "progress", label: "Progress", kind: "number", references: "" },
      { name: "assignee_id", label: "Assignee", kind: "uuid", references: "user" },
    ],
    versions: [
      { id: "a1", number: 1, at: "2026-09-01T10:00:00Z", action: "CREATE", actor: "Ada Administrator", actor_id: "u-1",
        message: "created", changed: ["title", "priority", "progress", "assignee_id"], restored_from: null, state: base },
      { id: "a2", number: 2, at: "2026-09-02T10:00:00Z", action: "UPDATE", actor: "Mara Manager", actor_id: "u-2",
        message: "updated", changed: ["priority"], restored_from: null, state: { ...base, priority: "HIGH" } },
      { id: "a3", number: 3, at: "2026-09-03T10:00:00Z", action: "UPDATE", actor: "Mara Manager", actor_id: "u-2",
        message: "updated", changed: ["title", "progress"], restored_from: null,
        state: { ...base, priority: "HIGH", title: "Probe task, renamed", progress: 60 } },
    ],
    current: 3, as_of: null, references: { user: { "u-1": "Ada Administrator" } }, can_restore: true,
    updated_at: "2026-09-03T10:00:00Z",
  };
}

export function fresh(): State {
  return {
    contracts: [
      contract({ id: "ctr-1", reference: "CTR-00001", stage: "UPCOMING" }),
      contract({ id: "ctr-2", reference: "CTR-00002", stage: "NEGOTIATION", stage_label: "In negotiation", probability: 65,
        customer: { id: "cus-2", name: "Brightpath Works", code: "CUS-00002" }, at_risk: true, health_band: "CRITICAL",
        health_score: 31, rank: 2048 }),
      contract({ id: "ctr-3", reference: "CTR-00003", stage: "RENEWED", stage_label: "Renewed", probability: 100,
        days_to_end: -20, end_date: "2026-08-14", closed_at: "2026-08-10T10:00:00Z" }),
    ],
    model: JSON.parse(JSON.stringify(MODEL)) as HealthModel,
    watches: [
      watch({ id: "w-1", name: "New tickets per day", last_status: "ANOMALY", open_anomalies: 1, last_anomaly_at: "2026-09-02T00:00:00Z" }),
      watch({ id: "w-2", name: "Order revenue per week", dataset: "order", measure: "sum", measure_field: "total",
        granularity: "week", muted: true, snoozed_until: "2026-09-05T10:00:00Z", last_status: "NO_DATA" }),
    ],
    anomalies: [anomaly({ id: "an-1", watch_id: "w-1" }),
      anomaly({ id: "an-2", watch_id: "w-1", direction: "down", status: "ACKNOWLEDGED", value: 0, zscore: -3.2,
        notified: false, suppressed_reason: "snoozed", bucket_at: "2026-08-20T00:00:00+00:00" })],
    links: [{
      id: "l-1", dashboard_id: "d-1", token: "tok-open-123456", path: "/share/dashboards/tok-open-123456",
      label: "Board pack", status: "ACTIVE", has_password: false, expires_at: null, revoked_at: null, allow_embed: true,
      allowed_origins: ["https://intranet.example"], view_count: 3, last_viewed_at: "2026-09-02T10:00:00Z",
      created_by: "Ada Administrator", created_at: "2026-09-01T10:00:00Z",
    }],
    versions: versions(),
    restored: [],
    gridSaves: [],
  };
}

export let ra: State = fresh();

export function resetRecordsAnalytics(): void {
  ra = fresh();
}

export function board() {
  const columns = STAGES.map((stage) => {
    const cards = ra.contracts.filter((c) => c.stage === stage).sort((a, b) => a.rank - b.rank) as ContractCard[];
    return {
      stage, label: LABEL[stage], probability: PROB[stage], count: cards.length,
      value: cards.reduce((s, c) => s + c.value, 0), weighted: cards.reduce((s, c) => s + c.weighted, 0),
      at_risk: cards.filter((c) => c.at_risk).length, cards,
    };
  });
  return { columns, summary: summary(), can_manage: true };
}

export function summary() {
  const open = ra.contracts.filter((c) => ["UPCOMING", "NEGOTIATION", "COMMITTED"].includes(c.stage));
  return {
    open: open.length, pipeline: open.reduce((s, c) => s + c.value, 0), weighted: open.reduce((s, c) => s + c.weighted, 0),
    at_risk: open.filter((c) => c.at_risk).length, at_risk_value: open.filter((c) => c.at_risk).reduce((s, c) => s + c.value, 0),
    due_90: open.length,
  };
}

export const PUBLIC: PublicDashboard = {
  dashboard: { name: "Board pack", description: "Weekly numbers", icon: null, columns: 12, period: "last_30_days",
    owner: "Ada Administrator", updated_at: "2026-09-01T10:00:00Z" },
  widgets: [
    { id: "pw-1", kind: "KPI", title: "Open tickets", subtitle: null, x: 0, y: 0, width: 3, height: 2,
      data: { type: "metrics", gauge: false, strip: false, metric: null, metrics: [{ key: "total", label: "Tickets", value: 600, format: "number" }] } },
    { id: "pw-2", kind: "ANALYTICS", title: "Orders", subtitle: null, x: 3, y: 0, width: 6, height: 2,
      data: { type: "metrics", gauge: false, strip: true, metric: null, metrics: [
        { key: "total", label: "Orders", value: 800, format: "number" }, { key: "revenue", label: "Revenue", value: 1200000, format: "currency" }] } },
    { id: "pw-3", kind: "GAUGE", title: "Progress", subtitle: null, x: 9, y: 0, width: 3, height: 2,
      data: { type: "metrics", gauge: true, strip: false, metric: null, metrics: [{ key: "p", label: "Average progress", value: 42, format: "percent" }] } },
    { id: "pw-4", kind: "BAR_CHART", title: "By status", subtitle: null, x: 0, y: 2, width: 6, height: 3,
      data: { type: "chart", chart: "bar", result: {
        resource_type: "ticket", resource_label: "Tickets", path: "/tickets",
        dimensions: [{ field: "status", label: "Status", kind: "enum", granularity: "" }],
        measures: [{ key: "count", label: "Count", aggregation: "count", field: "", format: "number" }],
        rows: [{ keys: ["OPEN"], labels: ["Open"], values: { count: 12 } }], totals: { count: 12 }, matched: 12,
        truncated: false, other: null, period: { key: "all_time", field: "created_at", from: null, to: null },
        description: "Tickets by status", generated_at: "2026-09-03T10:00:00Z" } as never } },
    { id: "pw-5", kind: "TABLE", title: "Latest", subtitle: null, x: 6, y: 2, width: 6, height: 3,
      data: { type: "rows", table: true, columns: [{ name: "code", label: "Code" }, { name: "status", label: "Status" }],
        title_field: "name", status_field: "status", items: [{ id: "r1", code: "CUS-1", status: "ACTIVE" }] } },
    { id: "pw-6", kind: "LIST", title: "Newest", subtitle: null, x: 0, y: 5, width: 4, height: 2,
      data: { type: "rows", table: false, columns: [], title_field: "title", status_field: "status",
        items: [{ id: "t1", title: "Fix the importer", status: "NEW" }] } },
    { id: "pw-7", kind: "MAIL", title: "My mail", subtitle: null, x: 4, y: 5, width: 4, height: 2,
      data: { type: "private", message: "This widget shows a personal workspace and is not published." } },
    { id: "pw-8", kind: "KPI", title: "Broken", subtitle: null, x: 8, y: 5, width: 4, height: 2,
      data: { type: "error", message: "Unknown dataset." } },
  ],
  link: { label: "Board pack", expires_at: "2026-10-01T00:00:00Z", embedded: false },
  generated_at: "2026-09-03T10:00:00Z",
};
