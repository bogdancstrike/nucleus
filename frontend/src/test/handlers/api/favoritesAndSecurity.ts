/** Mocked API: favourites, recents and the security page. */

import { http, HttpResponse } from "msw";
import { bookmarkList, bookmarkRows, recentList, recentRows, securityEventRows, securityOverview, sessionList, sessionOf, sessionRows, signInRows } from "../../fixtures/securityAndFavorites";
import { echo } from "../../fixtures/session";

export const favoriteSecurityHandlers = [
  // ── Favorites and recents (§38, §39) ──────────────────────────────────
  // `order` before `:id`, for the reason the audit export is: MSW matches
  // path segments loosely, so `:id` would swallow it.
  http.put("/platform/favorites/order", async ({ request }) => {
    const body = (await request.json()) as { order: string[] };
    body.order.forEach((id, index) => {
      const found = bookmarkRows.find((row) => row["id"] === id);
      if (found) found["position"] = index + 1;
    });
    return HttpResponse.json(bookmarkList());
  }),
  http.get("/platform/favorites", ({ request }) => echo(request, bookmarkList())),
  http.post("/platform/favorites", async ({ request }) => {
    const body = (await request.json()) as Record<string, string>;
    const highest = bookmarkRows.reduce(
      (top, row) => Math.max(top, Number(row["position"])),
      0,
    );
    // Idempotent on (type, id), as the service is: a star is a toggle
    // somebody double-clicks.
    const existing = bookmarkRows.find(
      (row) =>
        row["resource_type"] === body["resource_type"] &&
        row["resource_id"] === body["resource_id"],
    );
    if (existing) {
      existing["label"] = body["label"];
      existing["url"] = body["url"];
    } else {
      bookmarkRows.push({
        id: `fav-${body["resource_id"]}`,
        resource_type: body["resource_type"],
        resource_id: body["resource_id"],
        label: body["label"],
        url: body["url"],
        icon: body["icon"] ?? null,
        position: highest + 1,
        added_at: "2026-09-08T10:00:00Z",
      });
    }
    return HttpResponse.json(bookmarkList(), { status: 201 });
  }),
  http.delete("/platform/favorites/:id", ({ params }) => {
    const index = bookmarkRows.findIndex((row) => row["id"] === params["id"]);
    if (index < 0) {
      return HttpResponse.json(
        { error: "not_found", message: "That favourite does not exist.", details: {} },
        { status: 404 },
      );
    }
    bookmarkRows.splice(index, 1);
    return HttpResponse.json(bookmarkList());
  }),
  http.get("/platform/recents", ({ request }) => echo(request, recentList())),
  http.delete("/platform/recents", () => {
    const cleared = recentRows.length;
    recentRows.length = 0;
    // The bookmarks are untouched: one was a decision, the other a
    // by-product.
    return HttpResponse.json({ cleared, ...recentList() });
  }),
  // ── Security (§41) ────────────────────────────────────────────────────
  http.get("/platform/security/overview", ({ request }) =>
    echo(request, securityOverview()),
  ),
  http.post("/platform/security/sessions/revoke-others", () => {
    // Keeps the current one, for the reason the service does: an operation
    // that signed you out too would make its own result unviewable.
    let revoked = 0;
    sessionRows.forEach((row, index) => {
      if (row["state"] === "ACTIVE" && !row["current"]) {
        sessionRows[index] = sessionOf({ ...row, revoked_at: "2026-09-08T09:30:00Z" });
        revoked += 1;
      }
    });
    return HttpResponse.json({ revoked, ...sessionList() });
  }),
  http.get("/platform/security/sessions", ({ request }) => echo(request, sessionList())),
  http.delete("/platform/security/sessions/:id", ({ params }) => {
    const index = sessionRows.findIndex((row) => row["id"] === params["id"]);
    if (index < 0 || sessionRows[index]!["state"] !== "ACTIVE") {
      return HttpResponse.json(
        { error: "conflict", message: "That session cannot be signed out.", details: {} },
        { status: 409 },
      );
    }
    const gone = sessionOf({ ...sessionRows[index], revoked_at: "2026-09-08T09:30:00Z" });
    sessionRows[index] = gone;
    return HttpResponse.json(gone);
  }),
  http.put("/platform/security/sessions/:id", async ({ request, params }) => {
    const body = (await request.json()) as { trusted?: boolean };
    const index = sessionRows.findIndex((row) => row["id"] === params["id"]);
    if (index < 0) {
      return HttpResponse.json(
        { error: "not_found", message: "That session does not exist.", details: {} },
        { status: 404 },
      );
    }
    const updated = sessionOf({ ...sessionRows[index], trusted: Boolean(body.trusted) });
    sessionRows[index] = updated;
    return HttpResponse.json(updated);
  }),
  http.get("/platform/security/sign-ins", ({ request }) => {
    const query = new URL(request.url).searchParams;
    const result = query.get("result") ?? "";
    const items = signInRows.filter((row) => !result || row["result"] === result);
    return echo(request, {
      items,
      total: items.length,
      page: 1,
      page_size: 25,
      pages: 1,
      facets: {},
      window_days: 90,
    });
  }),
  http.put("/platform/security/events/:id", async ({ request, params }) => {
    const body = (await request.json()) as { resolved?: boolean };
    const index = securityEventRows.findIndex((row) => row["id"] === params["id"]);
    if (index < 0) {
      return HttpResponse.json(
        { error: "not_found", message: "That event does not exist.", details: {} },
        { status: 404 },
      );
    }
    const updated = { ...securityEventRows[index], resolved: Boolean(body.resolved) };
    securityEventRows[index] = updated;
    return HttpResponse.json(updated);
  }),
  http.get("/platform/security/events", ({ request }) =>
    echo(request, {
      items: securityEventRows,
      total: securityEventRows.length,
      page: 1,
      page_size: 25,
      pages: 1,
      facets: {},
    }),
  ),
];
