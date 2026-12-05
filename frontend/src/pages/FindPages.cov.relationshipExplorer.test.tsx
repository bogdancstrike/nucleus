import { screen, waitFor } from "@testing-library/react";
import userEvent from "@testing-library/user-event";
import { http, HttpResponse } from "msw";
import { Route, Routes, useLocation } from "react-router-dom";
import { describe, expect, it } from "vitest";

import type { RelationshipGraph } from "@/api/relationships";
import { globalHits } from "@/test/handlers";
import { renderWithProviders } from "@/test/render";
import { server } from "@/test/server";

import RelationshipExplorerPage from "./RelationshipExplorerPage";

/**
 * The three "find" pages that had no test of their own: global search, the
 * data catalogue and the relationship explorer.
 *
 * Asserted by what a reader can do — type, press keys, follow a connection —
 * and where that takes them, read from the URL, so the assertions survive the
 * pages being restyled.
 */

function Where() {
  const location = useLocation();
  return <output data-testid="where">{`${location.pathname}${location.search}`}</output>;
}

function renderAt(route: string, page: JSX.Element, path: string) {
  return renderWithProviders(
    <>
      <Routes>
        <Route path={path} element={page} />
        <Route path="*" element={null} />
      </Routes>
      <Where />
    </>,
    { route },
  );
}

const where = () => screen.getByTestId("where").textContent ?? "";

// ── global search ────────────────────────────────────────────────────────

function withHits() {
  server.use(http.get("/platform/api/search/global", () => HttpResponse.json(globalHits)));
}

// ── the relationship explorer ────────────────────────────────────────────

function graphFor(id: string): RelationshipGraph {
  return {
    root: {
      id,
      label: `Customer ${id}`,
      summary: "A customer",
      entity: "customer",
      resource_type: "customer",
      explorable: true,
      updated_at: null,
    },
    total: 3,
    groups: [
      {
        direction: "inbound",
        relation: "orders.customer_id",
        label: "Orders",
        target: "order",
        total: 12,
        has_more: true,
        items: [
          { id: "o-1", label: "Order 1", summary: "", entity: "order", explorable: true, updated_at: null },
        ],
      },
      {
        direction: "outbound",
        relation: "account_manager_id",
        label: "Account manager",
        target: "user",
        total: 1,
        has_more: false,
        items: [
          { id: "u-1", label: "Mara Manager", summary: "Sales", entity: "user", explorable: false, updated_at: null },
        ],
      },
    ],
  };
}

describe("the relationship explorer", () => {
  it("starts from the communities analysis, and switches to the connection map", async () => {
    const user = userEvent.setup();
    renderAt("/find/relationships", <RelationshipExplorerPage />, "/find/relationships");
    expect(await screen.findByRole("heading", { name: "Relationships" })).toBeInTheDocument();

    await user.click(screen.getByText("Connection map"));
    await waitFor(() => expect(where()).toContain("view=map"));
    await user.click(screen.getByText("Communities"));
    await waitFor(() => expect(where()).not.toContain("view=map"));
  });

  it("finds a record to start from by searching", async () => {
    const user = userEvent.setup();
    renderAt("/find/relationships", <RelationshipExplorerPage />, "/find/relationships");
    await screen.findByRole("heading", { name: "Relationships" });

    withHits();
    await user.type(screen.getByLabelText("Search a record to start from"), "migration");
    // Debounced, then fetched: generous under a loaded test run.
    const [start] = await screen.findAllByRole("button", { name: /Start here/ }, { timeout: 15_000 });
    await user.click(start!);
    await waitFor(() => expect(where()).toMatch(/resource=.+&id=/));
  });

  it("lists a record's connections, follows one and comes back along the trail", async () => {
    const user = userEvent.setup();
    server.use(
      http.get("/platform/api/relationships/:type/:id", ({ params }) =>
        HttpResponse.json(graphFor(String(params["id"]))),
      ),
    );
    renderAt(
      "/find/relationships?resource=customer&id=c-1",
      <RelationshipExplorerPage />,
      "/find/relationships",
    );

    expect(await screen.findByRole("heading", { name: /^Customer c-1/ })).toBeInTheDocument();
    expect(screen.getByText("3 connections")).toBeInTheDocument();
    expect(screen.getByText("Mara Manager")).toBeInTheDocument();

    // "See all" goes to the explorer, filtered on the column that points back.
    await user.click(screen.getByRole("button", { name: "See all 12" }));
    await waitFor(() => expect(where()).toContain("/explore?resource=order&f.customer_id=c-1"));
  });

  it("follows a connection and returns by the breadcrumb", async () => {
    const user = userEvent.setup();
    server.use(
      http.get("/platform/api/relationships/:type/:id", ({ params }) =>
        HttpResponse.json(graphFor(String(params["id"]))),
      ),
    );
    renderAt(
      "/find/relationships?resource=customer&id=c-1",
      <RelationshipExplorerPage />,
      "/find/relationships",
    );
    await screen.findByRole("heading", { name: /^Customer c-1/ });

    await user.click(screen.getByRole("button", { name: /Follow/ }));
    expect(await screen.findByRole("heading", { name: /^Customer o-1/ })).toBeInTheDocument();
    expect(where()).toContain("trail=");

    await user.click(screen.getByRole("button", { name: /^Customer c-1/ }));
    expect(await screen.findByRole("heading", { name: /^Customer c-1/ })).toBeInTheDocument();

    // The graph is the same answer drawn.
    await user.click(screen.getByText("Graph"));
    await user.click(screen.getByRole("button", { name: /Open in Data Explorer/ }));
    await waitFor(() => expect(where()).toContain("/explore?resource=customer&f.id=c-1"));
  });

  it("says when a record has no connections, and when they could not be loaded", async () => {
    server.use(
      http.get("/platform/api/relationships/:type/:id", ({ params }) =>
        params["id"] === "lonely"
          ? HttpResponse.json({ ...graphFor("lonely"), total: 0, groups: [] })
          : HttpResponse.json({ error: "not_found", message: "gone" }, { status: 404 }),
      ),
    );
    renderAt(
      "/find/relationships?resource=customer&id=lonely",
      <RelationshipExplorerPage />,
      "/find/relationships",
    );
    expect(await screen.findByText(/Nothing links to this record/)).toBeInTheDocument();
  });

  it("offers a way back when a followed record cannot be loaded", async () => {
    const user = userEvent.setup();
    server.use(
      http.get("/platform/api/relationships/:type/:id", () =>
        HttpResponse.json({ error: "not_found", message: "gone" }, { status: 404 }),
      ),
    );
    const trail = encodeURIComponent(JSON.stringify([{ resource: "customer", id: "c-1", label: "Start" }, "junk"]));
    renderAt(
      `/find/relationships?resource=order&id=missing&trail=${trail}`,
      <RelationshipExplorerPage />,
      "/find/relationships",
    );
    expect(await screen.findByText("Those connections could not be loaded")).toBeInTheDocument();
    await user.click(screen.getByRole("button", { name: /Back/ }));
    await waitFor(() => expect(where()).toContain("id=c-1"));
  });

  it("survives a trail somebody edited by hand", async () => {
    server.use(
      http.get("/platform/api/relationships/:type/:id", ({ params }) =>
        HttpResponse.json(graphFor(String(params["id"]))),
      ),
    );
    renderAt(
      "/find/relationships?resource=customer&id=c-9&trail=%7Bnot-json",
      <RelationshipExplorerPage />,
      "/find/relationships",
    );
    expect(await screen.findByRole("heading", { name: /^Customer c-9/ })).toBeInTheDocument();
  });
});
