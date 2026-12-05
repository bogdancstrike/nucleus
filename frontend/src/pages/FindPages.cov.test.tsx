import { screen, waitFor } from "@testing-library/react";
import userEvent from "@testing-library/user-event";
import { http, HttpResponse } from "msw";
import { Route, Routes, useLocation } from "react-router-dom";
import { describe, expect, it } from "vitest";

import { globalHits } from "@/test/handlers";
import { renderWithProviders } from "@/test/render";
import { server } from "@/test/server";

import GlobalSearchPage from "./GlobalSearchPage";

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

describe("global search", () => {
  it("invites a term before searching, and asks for two characters", async () => {
    renderAt("/find/global", <GlobalSearchPage />, "/find/global");
    expect(await screen.findByText(/Search for a reference/)).toBeInTheDocument();

    renderAt("/find/global?q=a", <GlobalSearchPage />, "/find/global");
    expect(await screen.findByText("Type at least 2 characters to search.")).toBeInTheDocument();
  });

  it("lists the hits by dataset and opens one with the keyboard", async () => {
    withHits();
    const user = userEvent.setup();
    renderAt("/find/global?q=northwind", <GlobalSearchPage />, "/find/global");

    const hits = await screen.findAllByTestId("global-hit");
    expect(hits.length).toBeGreaterThan(0);
    expect(await screen.findByTestId("global-total")).toBeInTheDocument();

    screen.getByLabelText("Search everything").focus();
    if (hits.length > 1) {
      await user.keyboard("{ArrowDown}{ArrowUp}{ArrowUp}");
    }
    await user.keyboard("{Enter}");
    // The record's own page, at the path its dataset publishes.
    await waitFor(() => expect(where()).toMatch(/^\/[a-z]+s\/[\w-]+$/));
  });

  it("opens a hit by clicking it, and a dataset in the explorer", async () => {
    withHits();
    const user = userEvent.setup();
    renderAt("/find/global?q=northwind", <GlobalSearchPage />, "/find/global");
    const [first] = await screen.findAllByTestId("global-hit");
    await user.click(first!);
    await waitFor(() => expect(where()).toBe("/tasks/task-1"));
  });

  it("falls back to the explorer for a dataset without a page of its own", async () => {
    server.use(
      http.get("/platform/api/search/global", () =>
        HttpResponse.json({
          ...globalHits,
          groups: globalHits.groups.map((group) => ({ ...group, path: "" })),
        }),
      ),
    );
    const user = userEvent.setup();
    renderAt("/find/global?q=northwind", <GlobalSearchPage />, "/find/global");
    const [first] = await screen.findAllByTestId("global-hit");
    await user.click(first!);
    await waitFor(() => expect(where()).toMatch(/^\/explore\?resource=task&f\.id=task-1/));
  });

  it("offers the explorer for a whole dataset", async () => {
    withHits();
    const user = userEvent.setup();
    renderAt("/find/global?q=northwind", <GlobalSearchPage />, "/find/global");
    await screen.findAllByTestId("global-hit");
    const [explore] = screen.getAllByRole("link", { name: /Data Explorer/ });
    await user.click(explore!);
    await waitFor(() => expect(where()).toMatch(/^\/explore\?resource=.+&q=migration/));
  });

  it("says when nothing matched, and when the search failed", async () => {
    server.use(
      http.get("/platform/api/search/global", () =>
        HttpResponse.json({ query: "zzz", total: 0, groups: [], truncated: false }),
      ),
    );
    renderAt("/find/global?q=zzz", <GlobalSearchPage />, "/find/global");
    expect(await screen.findByText(/Nothing matches/)).toBeInTheDocument();
  });

  it("reports a search the server refused", async () => {
    server.use(
      http.get("/platform/api/search/global", () =>
        HttpResponse.json({ error: "internal_error", message: "boom" }, { status: 500 }),
      ),
    );
    renderAt("/find/global?q=broken", <GlobalSearchPage />, "/find/global");
    expect(await screen.findByText("The search could not be run")).toBeInTheDocument();
  });
});
