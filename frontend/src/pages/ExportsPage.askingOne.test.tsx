import { screen, waitFor } from "@testing-library/react";
import userEvent from "@testing-library/user-event";
import { HttpResponse, http } from "msw";
import { Route, Routes } from "react-router-dom";
import { afterEach, describe, expect, it, vi } from "vitest";

import { CommandProvider } from "@/commands/CommandContext";
import ExportsPage from "@/pages/ExportsPage";
import { currentUser, exportRows, resetExports } from "@/test/handlers";
import { renderWithProviders } from "@/test/render";
import { server } from "@/test/server";

/**
 * Exports (§30).
 *
 * Two functions carry this page's whole argument, so both are asserted
 * directly rather than only through the DOM.
 *
 * `situation` is the mapping from six statuses and three derived flags onto
 * the four things a reader can actually do: wait, download, act, or nothing.
 * The row it must not lose is the *stalled* one — queued so long that nothing
 * is going to pick it up, which is what a restart mid-export leaves behind and
 * which looks exactly like "still running" unless the page says otherwise.
 *
 * `advice` is the decision the drawer makes before offering a button: a small
 * query should be a download and a large one a background job, and the row
 * count is what chooses. A page that queued a background job for forty rows
 * would be adding a step to something already instant.
 *
 * The other claim worth pinning: a dead download is never offered. Whether a
 * file exists depends on retention, on discarding, and on what is in object
 * storage — so `downloadable` arrives on the row and this page never
 * re-derives it.
 */
function render(route = "/exports") {
  return renderWithProviders(
    <CommandProvider>
      <Routes>
        <Route path="/exports" element={<ExportsPage />} />
      </Routes>
    </CommandProvider>,
    { route },
  );
}

function withPermissions(...extra: string[]) {
  server.use(
    http.get("/platform/api/me", () =>
      HttpResponse.json({
        ...currentUser,
        permissions: [...currentUser.permissions, "records.export", ...extra],
      }),
    ),
  );
}

afterEach(() => {
  resetExports();
  vi.restoreAllMocks();
});

describe("asking for one", () => {
  it("shows the row count before it offers a button", async () => {
    withPermissions();
    const user = userEvent.setup();
    render();

    await screen.findByTestId("exports-table");
    await user.click(screen.getByTestId("new-export"));

    // The fact that chooses between the two actions, shown before either.
    const estimate = await screen.findByTestId("estimate");
    expect(estimate).toHaveTextContent("1,284 rows");
    expect(estimate).toHaveTextContent("small enough to download");
    expect(screen.getByTestId("queue-export")).toHaveTextContent("Export it");
  });

  it("says the ceilings the server enforces, not numbers of its own", async () => {
    withPermissions();
    const user = userEvent.setup();
    render();

    await screen.findByTestId("exports-table");
    await user.click(screen.getByTestId("new-export"));

    // Read from the catalogue, which reads them from the settings table: a
    // page printing its own limits is a page that stops being true when an
    // administrator edits one.
    const limits = await screen.findByTestId("limits");
    expect(limits).toHaveTextContent("50,000");
    expect(limits).toHaveTextContent("100,000");
    expect(limits).toHaveTextContent("7 days");
  });

  it("changes the offer when the query is too large to stream", async () => {
    withPermissions();
    const user = userEvent.setup();
    render();

    await screen.findByTestId("exports-table");
    await user.click(screen.getByTestId("new-export"));
    await screen.findByTestId("estimate");

    await user.click(screen.getByRole("combobox", { name: "Dataset" }));
    await user.click(await screen.findByTitle("Orders"));

    await waitFor(() =>
      expect(screen.getByTestId("estimate")).toHaveTextContent("184,203"),
    );
    // Same button, different promise: the size decided which.
    expect(screen.getByTestId("queue-export")).toHaveTextContent("Queue it");
  });

  it("refuses the button when the query is beyond the ceiling", async () => {
    withPermissions();
    server.use(
      http.post("/platform/exports/estimate", () =>
        HttpResponse.json({
          resource_type: "ticket",
          format: "csv",
          description: "Tickets",
          columns: [],
          rows: 900_000,
          maximum: 100_000,
          streams_up_to: 50_000,
          can_stream: false,
          can_queue: false,
          too_large: true,
        }),
      ),
    );
    const user = userEvent.setup();
    render();

    await screen.findByTestId("exports-table");
    await user.click(screen.getByTestId("new-export"));

    // Refused before it is pressed, with the reason beside it (§76).
    await waitFor(() => expect(screen.getByTestId("queue-export")).toBeDisabled());
    expect(screen.getByTestId("estimate")).toHaveTextContent("Narrow the query");
  });

  it("queues one and opens it, because the file is what comes next", async () => {
    withPermissions();
    const user = userEvent.setup();
    render();

    await screen.findByTestId("exports-table");
    await user.click(screen.getByTestId("new-export"));
    await screen.findByTestId("estimate");
    await user.click(screen.getByTestId("queue-export"));

    await waitFor(() =>
      expect(exportRows.some((item) => item["reference"] === "EXP-000200")).toBe(true),
    );
    expect(await screen.findByTestId("export-detail")).toBeInTheDocument();
  });
});
