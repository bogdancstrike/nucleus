/** The session the mocked API answers for: app metadata, health, the signed-in user, and the echo helper that returns the correlation id. */

import { CORRELATION_HEADER } from "@/config";
import { asText } from "@/lib/text";
import { HttpResponse } from "msw";

export const appMeta = {
  name: "Nucleus",
  description: "Enterprise Application Template Platform",
  version: "1.0.0",
  build: "dev",
  environment: "test",
  api_prefix: "/platform",
  server_time: "2026-09-03T12:00:00Z",
  auth: {
    issuer: "http://localhost:8080/realms/template",
    url: "http://localhost:8080",
    realm: "template",
    client_id: "template-spa",
    audience: "template-api",
  },
  features: { cache: true, tracing: false, auto_provision_users: true },
  limits: { max_upload_mb: 25 },
};

export const healthSnapshot = {
  status: "degraded" as const,
  degraded: ["identity"],
  service: "platform-api",
  environment: "test",
  version: "1.0.0",
  host: "test",
  pid: 1,
  python: "3.12.3",
  started_at: "2026-09-03T11:00:00Z",
  uptime_seconds: 3600,
  checked_at: "2026-09-03T12:00:00Z",
  checks: {
    database: { status: "healthy", latency_ms: 1.4 },
    cache: { status: "disabled", latency_ms: null },
    identity: { status: "unavailable", latency_ms: null, error: "connection refused" },
  },
};

export const currentUser = {
  user: {
    id: "00000000-0000-0000-0000-000000000001",
    email: "admin@nucleus.example",
    username: "admin",
    full_name: "Ada Administrator",
    first_name: "Ada",
    last_name: "Administrator",
    avatar_url: null,
    initials: "AA",
    phone: null,
    job_title: "Platform Administrator",
    status: "ACTIVE",
    locale: "en-US",
    timezone: "Europe/Bucharest",
    joined_at: "2025-01-01T00:00:00Z",
    last_seen_at: "2026-09-03T12:00:00Z",
    profile_completeness: 100,
    mfa_enabled: true,
  },
  role: {
    code: "ADMINISTRATOR",
    name: "Administrator",
    description: "Unrestricted access.",
    color: "#dc2626",
  },
  organization: { id: "org-1", name: "Northwind Partners", slug: "northwind" },
  department: { id: "dep-1", name: "Operations", code: "OPS" },
  team: { id: "team-1", name: "Team Atlas", slug: "atlas" },
  groups: [],
  // `records.update` and `tags.manage` because the fixture's administrator is
  // the account every component test signs in as, and applying a tag needs the
  // first while curating the vocabulary needs the second — a fixture whose
  // administrator cannot do what the real one can makes every control appear
  // disabled and every test assert the refusal instead of the feature.
  //
  // `records.delete` is deliberately *absent*: `AuthProvider.test` uses it as
  // its "a permission this profile lacks" case, and a check that answers yes
  // to everything is not a check. Nothing needs it here — the delete controls
  // read `can_delete` off the dataset declaration, which is the server's own
  // answer for this caller.
  permissions: [
    "admin.access", "records.view", "records.update", "records.bulk",
    "users.view", "health.view", "tags.manage",
  ],
  // Every flag this product reads, and whether it is on — a *map*, so an
  // absent key can mean "nothing is gating this" rather than "switched off".
  // The tests that care about a flag being off patch this fixture.
  features: {
    "advanced-search": true,
    "bulk-operations": true,
    "command-palette": true,
    "csv-import": true,
    "dashboard-builder": true,
    "kanban-board": true,
    "report-scheduling": true,
    "saved-views": true,
  } as Record<string, boolean>,
  preferences: {
    appearance: {
      theme: "system" as const,
      density: "middle" as const,
      sidebar_collapsed: false,
    },
    formats: {
      date: "YYYY-MM-DD" as const,
      time: "24h" as const,
      number: "1,234.56" as const,
    },
    defaults: { page_size: 25 as const, landing_page: "dashboard" },
    notifications: {
      popups: "all" as const,
      popup_categories: [] as string[],
      sound: false,
      popup_seconds: 4 as const,
      popup_placement: "bottomRight" as const,
      popup_style: "full" as const,
    },
    mail: {
      default_folder: "INBOX",
      preview: "right" as const,
      mark_read_on_open: true,
      signature: "",
    },
  },
  session: {
    id: "session-1",
    impersonating: false,
    impersonator_id: null,
    impersonator_label: null,
  },
};

/** Echoes the correlation id back, exactly as the real server does. */
/**
 * A local name for `lib/text.asText`, which these fixtures already imported.
 *
 * They hold `Record<string, unknown>`, and `String(value)` renders
 * "[object Object]" for anything that is not a primitive — a slip eslint has
 * caught four times here. The shared helper existed all along; the mistake was
 * reaching for `String` rather than for it.
 */
export const text = asText;

export function echo<T extends object>(request: Request, body: T, status = 200) {
  return HttpResponse.json(body, {
    status,
    headers: { [CORRELATION_HEADER]: request.headers.get(CORRELATION_HEADER) ?? "" },
  });
}
