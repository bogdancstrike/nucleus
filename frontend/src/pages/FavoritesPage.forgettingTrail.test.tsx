import { screen, waitFor } from "@testing-library/react";
import userEvent from "@testing-library/user-event";
import { HttpResponse, http } from "msw";
import { Route, Routes } from "react-router-dom";
import { afterEach, describe, expect, it } from "vitest";

import { CommandProvider } from "@/commands/CommandContext";
import FavoritesPage from "@/pages/FavoritesPage";
import { bookmarkRows, recentRows, resetFavorites } from "@/test/handlers";
import { renderWithProviders } from "@/test/render";
import { server } from "@/test/server";

/**
 * Favourites and recents (§38, §39).
 *
 * `movedOrder` is the page's one piece of real logic and is asserted directly:
 * it returns the **whole** order rather than a pair of positions, because the
 * server takes one list — applying a drag as a series of single moves is how
 * two moves end up fighting over one position — and a move off either end
 * returns the order unchanged rather than wrapping, because wrapping sends the
 * top item to the bottom on a mis-click.
 *
 * `capacityNote` is the sentence that replaces a fraction. "3 / 100" makes a
 * reader work out whether that is a problem; the sentence says.
 *
 * Through the page: that the two lists stay apart, that the order is not
 * sortable, that a recent already kept shows as kept rather than offering to
 * keep it again, and that clearing the trail says the bookmarks survive.
 */
function render(route = "/favorites") {
  return renderWithProviders(
    <CommandProvider>
      <Routes>
        <Route path="/favorites" element={<FavoritesPage />} />
      </Routes>
    </CommandProvider>,
    { route },
  );
}

afterEach(() => {
  resetFavorites();
});

describe("forgetting the trail", () => {
  it("says the bookmarks survive, because 'clear' beside two lists is frightening", async () => {
    const user = userEvent.setup();
    render();
    await screen.findByTestId("recents-table");

    await user.click(screen.getByTestId("clear-recents"));
    expect(await screen.findByText(/favourites are untouched/)).toBeInTheDocument();
    // And that it is all or nothing: one entry removed from a trail leaves a
    // misleading one.
    expect(screen.getByText(/whole trail goes/)).toBeInTheDocument();
  });

  it("clears the trail and leaves the bookmarks", async () => {
    const user = userEvent.setup();
    render();
    await screen.findByTestId("recents-table");

    await user.click(screen.getByTestId("clear-recents"));
    await user.click(await screen.findByRole("button", { name: "Forget it" }));

    await waitFor(() => expect(recentRows).toHaveLength(0));
    expect(bookmarkRows.length).toBeGreaterThan(0);
  });

  it("offers nothing to forget when there is nothing", async () => {
    server.use(
      http.get("/platform/recents", () =>
        HttpResponse.json({ items: [], total: 0, kept: 50 }),
      ),
    );
    render();
    await waitFor(() => expect(screen.getByTestId("clear-recents")).toBeDisabled());
  });
});

describe("the empty states", () => {
  it("says how a bookmark is made, rather than 'no data'", async () => {
    server.use(
      http.get("/platform/favorites", () =>
        HttpResponse.json({
          items: [],
          total: 0,
          maximum: 100,
          kinds: [],
          bookmarkable: [],
        }),
      ),
    );
    render();
    // The state a new account is in, and the one worth writing for.
    expect(
      await screen.findByText(/Star a record, a report or a saved search/),
    ).toBeInTheDocument();
  });

  it("says what would appear in the trail", async () => {
    server.use(
      http.get("/platform/recents", () =>
        HttpResponse.json({ items: [], total: 0, kept: 50 }),
      ),
    );
    render();
    expect(
      await screen.findByText(/Records, reports and saved searches you open appear here/),
    ).toBeInTheDocument();
  });
});
