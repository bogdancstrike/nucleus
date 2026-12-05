import { screen } from "@testing-library/react";
import { http, HttpResponse } from "msw";
import { describe, expect, it } from "vitest";

import type { DashboardWidget } from "@/api/dashboards";
import { explorerCatalogue } from "@/test/handlers";
import { renderWithProviders } from "@/test/render";
import { server } from "@/test/server";

import {
  AnnouncementsBody,
  CalendarBody,
  ExplorerBody,
  FavoritesBody,
  RelationshipsBody,
  type ModuleBodyProps
} from "./widgets/modules";

/**
 * The module widgets (§45): a window onto a page, answered by that page's own
 * endpoint.
 *
 * Each is checked three ways — what it draws from an answer, what it says
 * when the answer is empty, and that a refusal reaches the fallback the grid
 * passes in rather than throwing — by the links and words a reader sees.
 */

const resources = explorerCatalogue.items;

function widget(kind: string, config: Record<string, unknown> = {}): DashboardWidget {
  return {
    id: `w-${kind}`,
    kind: kind as DashboardWidget["kind"],
    title: kind,
    subtitle: null,
    x: 0,
    y: 0,
    width: 4,
    height: 3,
    position: 0,
    config: config,
  };
}

const fallback: ModuleBodyProps["fallback"] = (_error, subject) => (
  <div role="alert">could not read {subject}</div>
);

function draw(Body: (props: ModuleBodyProps) => JSX.Element, kind: string, config = {}) {
  return renderWithProviders(<Body widget={widget(kind, config)} resources={resources} fallback={fallback} />);
}

const refused = () => HttpResponse.json({ error: "forbidden", message: "no" }, { status: 403 });

const soon = new Date(Date.now() + 2 * 3_600_000).toISOString();
/**
 * A local calendar day, `offset` days from now. The agenda labels days in the
 * reader's zone, so a UTC date (`toISOString`) is yesterday's between local
 * midnight and the UTC one — and the test failed after midnight east of UTC.
 */
function localDay(offset = 0): string {
  const at = new Date();
  at.setDate(at.getDate() + offset);
  return `${at.getFullYear()}-${String(at.getMonth() + 1).padStart(2, "0")}-${String(at.getDate()).padStart(2, "0")}`;
}
const today = localDay();

describe("announcements", () => {
  it("lists them, pinned first and asking for acknowledgement", async () => {
    server.use(
      http.get("/platform/api/announcements", () =>
        HttpResponse.json({
          items: [
            { id: "a1", title: "Office move", is_pinned: true, read_at: null, requires_acknowledgement: true, acknowledged_at: null, publish_at: soon, created_at: soon },
            { id: "a2", title: "Lunch", is_pinned: false, read_at: soon, requires_acknowledgement: false, acknowledged_at: null, publish_at: null, created_at: soon },
          ],
          unread: 1,
        }),
      ),
    );
    draw(AnnouncementsBody, "ANNOUNCEMENTS", { category: "NEWS" });
    expect(await screen.findByText("Office move")).toBeInTheDocument();
    expect(screen.getByLabelText("Pinned")).toBeInTheDocument();
    expect(screen.getByText("acknowledge")).toBeInTheDocument();
    expect(screen.getByRole("link", { name: "1 unread" })).toBeInTheDocument();
  });

  it("says when nothing was announced, and falls back", async () => {
    server.use(http.get("/platform/api/announcements", () => HttpResponse.json({ items: [], unread: 0 })));
    draw(AnnouncementsBody, "ANNOUNCEMENTS");
    expect(await screen.findByText("Nothing has been announced")).toBeInTheDocument();
    server.use(http.get("/platform/api/announcements", refused));
    draw(AnnouncementsBody, "ANNOUNCEMENTS");
    expect(await screen.findByText("could not read announcements")).toBeInTheDocument();
  });
});

describe("the explorer's saved searches", () => {
  it("lists them with their dataset and rule count", async () => {
    server.use(
      http.get("/platform/api/saved-searches", () =>
        HttpResponse.json({
          items: [{ id: "s1", name: "Late orders", resource_type: "order", is_favorite: true, rule_count: 3 }],
        }),
      ),
    );
    draw(ExplorerBody, "EXPLORER", { entity: "order" });
    expect(await screen.findByRole("link", { name: /Late orders/ })).toHaveAttribute(
      "href",
      "/explore?resource=order&search=s1",
    );
    expect(screen.getByText("3 rules")).toBeInTheDocument();
    expect(screen.getByRole("link", { name: "Open the explorer" })).toHaveAttribute("href", "/explore?resource=order");
  });

  it("invites building one, and falls back", async () => {
    server.use(http.get("/platform/api/saved-searches", () => HttpResponse.json({ items: [] })));
    draw(ExplorerBody, "EXPLORER");
    expect(await screen.findByText(/No saved searches yet/)).toBeInTheDocument();
    server.use(http.get("/platform/api/saved-searches", refused));
    draw(ExplorerBody, "EXPLORER");
    expect(await screen.findByText("could not read saved searches")).toBeInTheDocument();
  });
});

describe("relationships", () => {
  it("lists the most connected records", async () => {
    draw(RelationshipsBody, "RELATIONSHIPS");
    expect(await screen.findByRole("link", { name: /links across/ })).toHaveAttribute("href", "/find/relationships");
  });

  it("says when nothing is connected, and falls back", async () => {
    server.use(
      http.get("/platform/api/relationships/overview", () =>
        HttpResponse.json({ nodes: [], edges: [], hubs: [], totals: { records: 0, entities: 0, relations: 0, links: 0 } }),
      ),
    );
    draw(RelationshipsBody, "RELATIONSHIPS");
    expect(await screen.findByText("Nothing is connected yet")).toBeInTheDocument();
    server.use(http.get("/platform/api/relationships/overview", refused));
    draw(RelationshipsBody, "RELATIONSHIPS");
    expect(await screen.findByText("could not read relationships")).toBeInTheDocument();
  });
});

describe("favourites", () => {
  it("lists bookmarks, or recent visits with their counts", async () => {
    server.use(
      http.get("/platform/favorites", () =>
        HttpResponse.json({ items: [{ id: "b1", url: "/orders/1", label: "Order 1", resource_type: "order" }] }),
      ),
      http.get("/platform/recents", () =>
        HttpResponse.json({
          items: [
            { id: "r1", url: "/tasks/1", label: "Task 1", resource_type: "task", visit_count: 5 },
            { id: "r2", url: "/tasks/2", label: "Task 2", resource_type: "task", visit_count: 1 },
          ],
        }),
      ),
    );
    draw(FavoritesBody, "FAVORITES");
    expect(await screen.findByRole("link", { name: /Order 1/ })).toHaveAttribute("href", "/orders/1");
    expect(screen.getByRole("link", { name: "All favourites" })).toBeInTheDocument();
    draw(FavoritesBody, "FAVORITES", { view: "recents" });
    expect(await screen.findByText("5 visits")).toBeInTheDocument();
    expect(screen.getByRole("link", { name: "All recents" })).toBeInTheDocument();
  });

  it("says when there is nothing yet, and falls back", async () => {
    server.use(
      http.get("/platform/favorites", () => HttpResponse.json({ items: [] })),
      http.get("/platform/recents", () => HttpResponse.json({ items: [] })),
    );
    draw(FavoritesBody, "FAVORITES");
    expect(await screen.findByText(/Nothing starred yet/)).toBeInTheDocument();
    draw(FavoritesBody, "FAVORITES", { view: "recents" });
    expect(await screen.findByText("Nowhere visited yet")).toBeInTheDocument();
    server.use(http.get("/platform/favorites", refused));
    draw(FavoritesBody, "FAVORITES");
    expect(await screen.findByText("could not read favourites")).toBeInTheDocument();
  });
});

describe("calendar", () => {
  it("lists what is coming, by day, asking for replies", async () => {
    const tomorrow = localDay(1);
    const later = localDay(3);
    server.use(
      http.get("/platform/api/calendar/events", () =>
        HttpResponse.json({
          items: [
            { id: "e2", event_id: "ev2", title: "Review", day: tomorrow, all_day: true, starts_at: `${tomorrow}T00:00:00Z`, color: "#123456", my_response: "ACCEPTED" },
            { id: "e1", event_id: "ev1", title: "Standup", day: today, all_day: false, starts_at: soon, color: "#654321", my_response: "NEEDS_ACTION" },
            { id: "e3", event_id: "ev3", title: "Offsite", day: later, all_day: false, starts_at: null, color: "#000", my_response: null },
          ],
          counts: { awaiting_response: 1 },
        }),
      ),
    );
    draw(CalendarBody, "CALENDAR", { days: 7 });
    expect(await screen.findByText("Standup")).toBeInTheDocument();
    expect(screen.getByText("Today")).toBeInTheDocument();
    expect(screen.getByText("Tomorrow")).toBeInTheDocument();
    expect(screen.getByText("all day")).toBeInTheDocument();
    expect(screen.getByText("reply")).toBeInTheDocument();
    expect(screen.getByLabelText("Accepted")).toBeInTheDocument();
    expect(screen.getByRole("link", { name: "1 awaiting your reply" })).toBeInTheDocument();
  });

  it("says when the window is empty, and falls back", async () => {
    server.use(
      http.get("/platform/api/calendar/events", () => HttpResponse.json({ items: [], counts: { awaiting_response: 0 } })),
    );
    draw(CalendarBody, "CALENDAR", { days: 1 });
    expect(await screen.findByText("Nothing in the next 1 day")).toBeInTheDocument();
    draw(CalendarBody, "CALENDAR");
    expect(await screen.findByText("Nothing in the next 7 days")).toBeInTheDocument();
    server.use(http.get("/platform/api/calendar/events", refused));
    draw(CalendarBody, "CALENDAR");
    expect(await screen.findByText("could not read calendar")).toBeInTheDocument();
  });
});
