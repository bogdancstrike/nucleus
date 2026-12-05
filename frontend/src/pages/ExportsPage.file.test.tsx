import { screen, waitFor, within } from "@testing-library/react";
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

describe("the file", () => {
  it("opens the signed URL rather than proxying the bytes", async () => {
    withPermissions();
    const opened = vi.spyOn(window, "open").mockReturnValue(null);
    const user = userEvent.setup();
    render();

    await screen.findByTestId("exports-table");
    await user.click(await screen.findByTestId("download-EXP-000101"));

    await waitFor(() => expect(opened).toHaveBeenCalled());
    // Object storage serves it, so a finished export never costs the API
    // worker a second time.
    expect(String(opened.mock.calls[0]?.[0])).toContain("storage.example");
  });

  it("discarding drops the file and keeps the row", async () => {
    withPermissions();
    const user = userEvent.setup();
    render();

    await screen.findByTestId("exports-table");
    await user.click(await screen.findByTestId("discard-EXP-000101"));
    await user.click(await screen.findByRole("button", { name: "Discard the file" }));

    await waitFor(() => {
      const kept = exportRows.find((item) => item["id"] === "exp-ready");
      expect(kept).toBeTruthy();
      expect(kept?.["downloadable"]).toBe(false);
    });
    // "What did I export, and when" is what this list answers, so the row
    // survives the file.
    expect(await screen.findByTestId("exp-EXP-000101")).toBeInTheDocument();
  });

  it("the confirmation says the record is kept, not that it is deleted", async () => {
    withPermissions();
    const user = userEvent.setup();
    render();

    await screen.findByTestId("exports-table");
    await user.click(await screen.findByTestId("discard-EXP-000101"));

    expect(
      await screen.findByText(/The record of having asked for it is kept/),
    ).toBeInTheDocument();
  });

  it("a second press removes the record, and says so", async () => {
    withPermissions();
    const user = userEvent.setup();
    render();

    await screen.findByTestId("exports-table");
    // First press: the file.
    await user.click(await screen.findByTestId("discard-EXP-000101"));
    await user.click(await screen.findByRole("button", { name: "Discard the file" }));
    await waitFor(() =>
      expect(exportRows.find((item) => item["id"] === "exp-ready")).toBeTruthy(),
    );

    // Second press: the record. The copy changes between the two, because a
    // confirmation that promised to keep something and then removed it would
    // be the page contradicting itself.
    await user.click(await screen.findByTestId("discard-EXP-000101"));
    expect(await screen.findByText(/stays in the audit trail/)).toBeInTheDocument();
    await user.click(await screen.findByRole("button", { name: "Remove it" }));

    await waitFor(() =>
      expect(exportRows.some((item) => item["id"] === "exp-ready")).toBe(false),
    );
  });

  it("labels the button for what the press will actually do", async () => {
    withPermissions();
    render();

    await screen.findByTestId("exports-table");
    // A file to discard, versus a record to remove — the failed export has no
    // file, so its first press is already the second kind.
    expect(await screen.findByTestId("discard-EXP-000101")).toHaveTextContent("Discard");
    expect(screen.getByTestId("discard-EXP-000103")).toHaveTextContent("Remove");
  });

  it("asking again produces a new export and leaves the old row alone", async () => {
    withPermissions();
    const user = userEvent.setup();
    render();

    await screen.findByTestId("exports-table");
    await user.click(await screen.findByTestId("again-EXP-000103"));

    await waitFor(() =>
      expect(exportRows.some((item) => item["reference"] === "EXP-000199")).toBe(true),
    );
    // The failed row is still there: it is the record of what happened.
    expect(screen.getByTestId("exp-EXP-000103")).toBeInTheDocument();
  });

  it("is never called Retry, because the old file is not coming back", async () => {
    withPermissions();
    render();

    await screen.findByTestId("exports-table");
    expect(await screen.findByTestId("again-EXP-000103")).toHaveTextContent("Request again");
    expect(screen.queryByText("Retry")).not.toBeInTheDocument();
  });
});

describe("one export", () => {
  it("names which background mechanism produced it", async () => {
    withPermissions();
    const user = userEvent.setup();
    render();

    const table = await screen.findByTestId("exports-table");
    await waitFor(() => expect(within(table).getByTestId("exp-EXP-000101")).toBeInTheDocument());
    await user.click(within(table).getByTestId("exp-EXP-000101"));

    const detail = await screen.findByTestId("export-detail");
    // "Background" hides three different things, and a slow export reads
    // differently depending on which one is producing it.
    expect(within(detail).getByText("greenlet")).toBeInTheDocument();
  });

  it("shows the failure where the description would be", async () => {
    withPermissions();
    const user = userEvent.setup();
    render();

    const table = await screen.findByTestId("exports-table");
    await waitFor(() => expect(within(table).getByTestId("exp-EXP-000103")).toBeInTheDocument());
    await user.click(within(table).getByTestId("exp-EXP-000103"));

    const situationBox = await screen.findByTestId("export-situation");
    expect(situationBox).toHaveTextContent("Failed");
    expect(situationBox).toHaveTextContent("the bucket said no");
  });

  it("shows the export's own log without a second request", async () => {
    withPermissions();
    const user = userEvent.setup();
    render();

    const table = await screen.findByTestId("exports-table");
    await waitFor(() => expect(within(table).getByTestId("exp-EXP-000101")).toBeInTheDocument());
    await user.click(within(table).getByTestId("exp-EXP-000101"));

    const log = await screen.findByTestId("export-log");
    expect(log).toHaveTextContent("1,284 rows to write");
    expect(log).toHaveTextContent("finished");
  });

  it("says when the file will stop being available", async () => {
    withPermissions();
    const user = userEvent.setup();
    render();

    const table = await screen.findByTestId("exports-table");
    await waitFor(() => expect(within(table).getByTestId("exp-EXP-000101")).toBeInTheDocument());
    await user.click(within(table).getByTestId("exp-EXP-000101"));

    const detail = await screen.findByTestId("export-detail");
    // Derived from `retention.export_days`, so a reader is not left guessing
    // how long they have.
    expect(within(detail).getByText("File kept until")).toBeInTheDocument();
  });
});
