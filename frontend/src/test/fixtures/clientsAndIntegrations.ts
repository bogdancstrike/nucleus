/** API clients and their credentials, and integrations. */

import { text } from "./session";

/**
 * API clients and their credentials (§25).
 *
 * The fixture mints a *different* secret each call and never stores it, so a
 * page that tried to read one back finds nothing — the same property the
 * service has. And it carries one client with no live key at all, which is the
 * state the page has to warn about rather than draw as "0 of 3".
 */
export const apiClientRows: Record<string, unknown>[] = [];

export let mintCounter = 0;

export function mintedSecret(): { secret: string; prefix: string } {
  mintCounter += 1;
  const secret = `nuc_fixture${String(mintCounter).padStart(4, "0")}abcdefghijklmnop`;
  return { secret, prefix: secret.slice(0, 12) };
}

export function credential(overrides: Record<string, unknown>): Record<string, unknown> {
  return {
    label: "Initial key",
    state: "ACTIVE",
    created_at: "2026-08-01T09:00:00Z",
    expires_at: null,
    last_used_at: "2026-09-07T09:00:00Z",
    revoked_at: null,
    rotated_from_id: null,
    ...overrides,
  };
}

export function apiClient(overrides: Record<string, unknown>): Record<string, unknown> {
  return {
    description: null,
    status: "ACTIVE",
    scopes: [],
    rate_limit_per_minute: 600,
    quota_per_day: 100000,
    requests_today: 0,
    requests_total: 0,
    error_rate: 0,
    last_used_at: null,
    allowed_ips: [],
    credential_count: 0,
    live_credentials: 0,
    created_at: "2026-08-01T09:00:00Z",
    ...overrides,
  };
}

export const API_CREDENTIALS: Record<string, Array<Record<string, unknown>>> = {};

export function seedApiClients(): void {
  apiClientRows.length = 0;
  mintCounter = 0;
  for (const key of Object.keys(API_CREDENTIALS)) delete API_CREDENTIALS[key];

  apiClientRows.push(
    apiClient({
      id: "cli-warehouse", name: "Warehouse sync", client_id: "nuc-warehouse01",
      scopes: ["records.view", "records.update"],
      requests_total: 3_778_870, requests_today: 4_120, error_rate: 0.028,
      last_used_at: "2026-09-08T08:00:00Z",
      credential_count: 2, live_credentials: 1,
    }),
    // Every key gone: the page must say it cannot call at all, not "0 of 1".
    apiClient({
      id: "cli-retired", name: "Old importer", client_id: "nuc-importer01",
      status: "SUSPENDED", scopes: ["records.import"],
      credential_count: 1, live_credentials: 0,
    }),
  );

  API_CREDENTIALS["cli-warehouse"] = [
    credential({ id: "cred-live", prefix: "nuc_live0001", label: "Current key" }),
    credential({
      id: "cred-old", prefix: "nuc_old00001", label: "Rotated out",
      state: "REVOKED", revoked_at: "2026-09-01T09:00:00Z",
    }),
  ];
  API_CREDENTIALS["cli-retired"] = [
    credential({
      id: "cred-expired", prefix: "nuc_exp00001", label: "Expired key",
      state: "EXPIRED", expires_at: "2026-08-20T09:00:00Z",
    }),
  ];
}

seedApiClients();

export function resetApiClients(): void {
  seedApiClients();
}

export const API_REQUESTS = [
  {
    id: "req-1", requested_at: "2026-09-08T08:00:00Z", method: "GET",
    path: "/platform/api/records/project", status_code: 200, duration_ms: 42,
    ip_address: "10.0.0.4", bytes_out: 8120,
  },
  {
    id: "req-2", requested_at: "2026-09-08T07:59:00Z", method: "POST",
    path: "/platform/api/records/order", status_code: 422, duration_ms: 12,
    ip_address: "10.0.0.4", bytes_out: 210,
  },
];

/**
 * Connected systems (§26).
 *
 * The fixture carries the four states the page has to draw differently, and
 * one of them is the row this screen exists for: switched *on* and failing.
 * `state` and `configured` are computed from `required_settings` against the
 * configuration exactly as the service computes them, so a page that trusted a
 * stored word would disagree with the fixture the way it disagreed with the
 * database.
 */
export const integrationRows: Record<string, unknown>[] = [];

export const REDACTION = "••••••••";

export function integrationOf(overrides: Record<string, unknown>): Record<string, unknown> {
  const row = {
    description: null,
    enabled: false,
    status: "DISCONNECTED",
    required_settings: ["base_url", "secret_ref"],
    configuration: { base_url: "https://api.example", secret_ref: "TOKEN_REF", timeout_seconds: 30 },
    last_connected_at: null,
    last_error: null,
    last_error_at: null,
    icon: null,
    docs_url: "https://docs.example/integrations",
    ...overrides,
  } as Record<string, unknown>;

  // Derived here, the same way the service derives them.
  const configuration = row["configuration"] as Record<string, unknown>;
  const missing = (row["required_settings"] as string[]).filter(
    (name) => !text(configuration[name]).trim(),
  );
  const stored = String(row["status"]);
  return {
    ...row,
    configured: missing.length === 0,
    missing_settings: missing,
    state:
      missing.length > 0
        ? "NOT_CONFIGURED"
        : stored === "NOT_CONFIGURED"
          ? "DISCONNECTED"
          : stored,
  };
}

export function seedIntegrations(): void {
  integrationRows.length = 0;
  integrationRows.push(
    integrationOf({
      id: "int-slack", key: "slack", name: "Slack", provider: "Slack",
      category: "MESSAGING", enabled: true, status: "CONNECTED",
      last_connected_at: "2026-09-08T07:00:00Z",
    }),
    // The row this page exists for: somebody switched it on, and it is failing.
    integrationOf({
      id: "int-github", key: "github", name: "GitHub", provider: "GitHub",
      category: "SOURCE_CONTROL", enabled: true, status: "ERROR",
      last_error: "401 from the provider: token expired.",
      last_error_at: "2026-09-08T06:00:00Z",
      last_connected_at: "2026-09-01T06:00:00Z",
    }),
    // Missing a required setting, so `NOT_CONFIGURED` is a fact.
    integrationOf({
      id: "int-stripe", key: "stripe", name: "Stripe", provider: "Stripe",
      category: "PAYMENTS",
      configuration: { base_url: "https://api.stripe.example", timeout_seconds: 30 },
    }),
    integrationOf({
      id: "int-okta", key: "okta", name: "Okta", provider: "Okta",
      category: "IDENTITY", status: "DISCONNECTED",
    }),
  );
}

seedIntegrations();

export function resetIntegrations(): void {
  seedIntegrations();
}

/** What the detail endpoint shows: sensitive names redacted, not omitted. */
export function visibleConfiguration(row: Record<string, unknown>): Record<string, unknown> {
  const configuration = row["configuration"] as Record<string, unknown>;
  const out: Record<string, unknown> = {};
  for (const [name, value] of Object.entries(configuration)) {
    out[name] = /(secret|token|password|key|credential)/i.test(name) && value ? REDACTION : value;
  }
  return out;
}
