/** The security page's sessions and events, and favourites and recents. */

import { text } from "./session";

// ── Security (§41) ──────────────────────────────────────────────────────
//
// The states this page has to keep apart: the session you are reading from,
// a live one you have not recognised, one somebody signed out, and one that
// expired on its own. Plus a failed sign-in, because that is the row the
// page exists to show.
//
// Everything derived is derived the way `services/security.py` derives it —
// including `current`, which comes from the *request's* session rather than
// from a stored column, and `can_revoke`, which is true only of a live one.

export const sessionRows: Record<string, unknown>[] = [];

export const signInRows: Record<string, unknown>[] = [];

export const securityEventRows: Record<string, unknown>[] = [];

/** Which session the fixture's requests are "from". */
export const CURRENT_SESSION = "sess-here";

export function sessionOf(overrides: Record<string, unknown>): Record<string, unknown> {
  const row = {
    device: "Chrome",
    user_agent: "Mozilla/5.0 (X11; Linux x86_64) Chrome/140.0",
    ip_address: "198.51.100.4",
    location: "Bucharest, RO",
    trusted: false,
    signed_in_at: "2026-09-01T08:00:00Z",
    last_seen_at: "2026-09-08T09:00:00Z",
    expires_at: "2026-09-15T08:00:00Z",
    revoked_at: null,
    ...overrides,
  } as Record<string, unknown>;

  // Compared as *dates*, not as strings, and through `asText` rather than
  // `String` — the fifth time this file has been caught by
  // `no-base-to-string`, and the fifth time the answer was the helper it
  // already imports.
  const expiry = text(row["expires_at"]);
  row["state"] =
    row["revoked_at"] !== null
      ? "REVOKED"
      : expiry && new Date(expiry) <= new Date("2026-09-08T00:00:00Z")
        ? "EXPIRED"
        : "ACTIVE";
  row["current"] = row["id"] === CURRENT_SESSION;
  row["can_revoke"] = row["state"] === "ACTIVE";
  return row;
}

export function seedSecurity(): void {
  sessionRows.length = 0;
  sessionRows.push(
    sessionOf({ id: CURRENT_SESSION, device: "Firefox", trusted: true }),
    // Live and not recognised: the row somebody scans for.
    sessionOf({ id: "sess-mobile", device: "Mobile", ip_address: "203.0.113.77" }),
    sessionOf({ id: "sess-gone", device: "Safari", revoked_at: "2026-09-05T10:00:00Z" }),
    // Expired on its own, which is not the same as signed out.
    sessionOf({ id: "sess-old", device: "Edge", expires_at: "2026-08-01T08:00:00Z" }),
  );

  signInRows.length = 0;
  signInRows.push(
    {
      id: "in-ok", result: "SUCCESS", reason: null, method: "SSO", device: "Firefox",
      ip_address: "198.51.100.4", location: "Bucharest, RO", at: "2026-09-08T09:00:00Z",
    },
    {
      id: "in-bad", result: "FAILURE", reason: "Wrong password", method: "PASSWORD",
      device: "Unknown", ip_address: "203.0.113.9", location: "Unknown",
      at: "2026-09-07T22:14:00Z",
    },
  );

  securityEventRows.length = 0;
  securityEventRows.push(
    {
      id: "ev-device", kind: "NEW_DEVICE_SIGN_IN", severity: "INFO",
      title: "Sign-in from a new device",
      description: "A device this account has not been seen on before.",
      ip_address: "203.0.113.77", resolved: false, at: "2026-09-07T22:20:00Z", details: {},
    },
    {
      id: "ev-travel", kind: "IMPOSSIBLE_TRAVEL", severity: "CRITICAL",
      title: "Sign-ins from distant locations in a short window",
      description: "Bucharest and São Paulo within eleven minutes.",
      ip_address: "203.0.113.9", resolved: false, at: "2026-09-07T22:25:00Z", details: {},
    },
    {
      id: "ev-done", kind: "MFA_ENABLED", severity: "INFO",
      title: "Two-factor authentication enabled", description: null,
      ip_address: "198.51.100.4", resolved: true, at: "2026-09-01T08:05:00Z", details: {},
    },
  );
}

seedSecurity();

export function resetSecurity(): void {
  seedSecurity();
}

/** Session counts, derived as the service derives them. */
export function sessionList(): Record<string, unknown> {
  const active = sessionRows.filter((row) => row["state"] === "ACTIVE");
  return {
    items: sessionRows,
    total: sessionRows.length,
    active: active.length,
    others: active.filter((row) => !row["current"]).length,
    current_known: true,
  };
}

export function securityOverview(): Record<string, unknown> {
  const failures = signInRows.filter((row) => row["result"] !== "SUCCESS");
  const unresolved = securityEventRows.filter((row) => !row["resolved"]);
  const list = sessionList();
  const lastSuccess = signInRows.find((row) => row["result"] === "SUCCESS");
  return {
    window_days: 90,
    active_sessions: list["active"],
    other_sessions: list["others"],
    current_known: true,
    failed_sign_ins: failures.length,
    // The threshold is the *server's*: three, from `FAILURES_WORTH_SAYING`.
    failures_worth_saying: failures.length >= 3,
    failure_addresses: [
      ...new Set(failures.map((row) => text(row["ip_address"]))),
    ].filter(Boolean),
    unresolved_events: unresolved.length,
    last_signed_in_at: lastSuccess ? lastSuccess["at"] : null,
    last_signed_in_from: lastSuccess ? lastSuccess["ip_address"] : null,
    last_signed_in_on: lastSuccess ? lastSuccess["device"] : null,
  };
}

// ── Favorites and recents (§38, §39) ────────────────────────────────────
//
// Bookmarks of three kinds, so the page can be seen to keep several — the
// old design could not put a report or a saved search here at all — plus a
// recents list where one entry is already kept and one is not, which is the
// pair the star column has to render differently.

export const bookmarkRows: Record<string, unknown>[] = [];

export const recentRows: Record<string, unknown>[] = [];

export function seedFavorites(): void {
  bookmarkRows.length = 0;
  bookmarkRows.push(
    {
      id: "fav-ticket", resource_type: "ticket", resource_id: "t-1",
      label: "Printer on fire", url: "/tickets/t-1", icon: "life-buoy",
      position: 1, added_at: "2026-09-01T08:00:00Z",
    },
    {
      id: "fav-report", resource_type: "report", resource_id: "r-1",
      label: "Tickets by severity", url: "/reports/r-1", icon: "bar-chart",
      position: 2, added_at: "2026-09-02T08:00:00Z",
    },
    {
      id: "fav-search", resource_type: "saved_search", resource_id: "s-1",
      label: "Open, mine, this week", url: "/search/saved/s-1", icon: "search",
      position: 3, added_at: "2026-09-03T08:00:00Z",
    },
  );

  recentRows.length = 0;
  recentRows.push(
    {
      id: "rec-new", resource_type: "customer", resource_id: "c-9",
      label: "Globex", url: "/customers/c-9", icon: "building",
      visited_at: "2026-09-08T09:00:00Z", visit_count: 12, is_favorite: false,
    },
    {
      id: "rec-kept", resource_type: "ticket", resource_id: "t-1",
      label: "Printer on fire", url: "/tickets/t-1", icon: "life-buoy",
      visited_at: "2026-09-08T08:00:00Z", visit_count: 3, is_favorite: true,
    },
  );
}

seedFavorites();

export function resetFavorites(): void {
  seedFavorites();
}

/** Counts per kind, derived as the service derives them. */
export function bookmarkList(): Record<string, unknown> {
  const kinds: Record<string, number> = {};
  for (const row of bookmarkRows) {
    const key = String(row["resource_type"]);
    kinds[key] = (kinds[key] ?? 0) + 1;
  }
  return {
    items: [...bookmarkRows].sort(
      (left, right) => Number(left["position"]) - Number(right["position"]),
    ),
    total: bookmarkRows.length,
    maximum: 100,
    kinds: Object.keys(kinds)
      .sort()
      .map((key) => ({ key, count: kinds[key] })),
    bookmarkable: [
      "board", "customer", "dashboard", "device", "order", "project",
      "report", "saved_search", "task", "ticket",
    ],
  };
}

export function recentList(): Record<string, unknown> {
  // `is_favorite` derived from the bookmarks, as the service derives it: the
  // page must not have to ask per row.
  const starred = new Set(
    bookmarkRows.map((row) => `${String(row["resource_type"])}:${String(row["resource_id"])}`),
  );
  return {
    items: recentRows.map((row) => ({
      ...row,
      is_favorite: starred.has(
        `${String(row["resource_type"])}:${String(row["resource_id"])}`,
      ),
    })),
    total: recentRows.length,
    kept: 50,
  };
}
