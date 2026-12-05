import { screen, waitFor, within } from "@testing-library/react";
import { HttpResponse, http } from "msw";
import { Route, Routes } from "react-router-dom";
import { afterEach, describe, expect, it, vi } from "vitest";

import type { ExportEstimate, ExportRow } from "@/api/exports";
import { CommandProvider } from "@/commands/CommandContext";
import ExportsPage, { advice, situation, tone } from "@/pages/ExportsPage";
import { currentUser, resetExports } from "@/test/handlers";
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

const row = (overrides: Partial<ExportRow>): ExportRow =>
  ({
    id: "e",
    reference: "EXP-000001",
    name: "Tickets — CSV",
    status: "SUCCEEDED",
    resource_type: "ticket",
    format: "csv",
    description: "Tickets",
    columns: [],
    rows: 10,
    size_bytes: 100,
    checksum: null,
    requested_at: null,
    started_at: null,
    finished_at: null,
    duration_ms: null,
    progress: 100,
    attempt: 1,
    max_attempts: 1,
    error_message: null,
    ran_as: "greenlet",
    expires_at: null,
    expired: false,
    stalled: false,
    downloadable: true,
    has_file: true,
    log_lines: [],
    ...overrides,
  });

const estimateOf = (overrides: Partial<ExportEstimate>): ExportEstimate =>
  ({
    resource_type: "ticket",
    format: "csv",
    description: "Tickets",
    columns: [],
    rows: 100,
    maximum: 100_000,
    streams_up_to: 50_000,
    can_stream: true,
    can_queue: true,
    too_large: false,
    ...overrides,
  });

describe("what an export's row comes to", () => {
  it("keeps stalled apart from still running", () => {
    // The distinction this page exists for. Both leave somebody with no file,
    // and only one of them is worth waiting for.
    expect(situation(row({ status: "QUEUED", stalled: true, downloadable: false }))).toBe(
      "Stopped without finishing — nothing is going to pick it up",
    );
    expect(situation(row({ status: "RUNNING", downloadable: false }))).toBe("Being produced");
    expect(situation(row({ status: "QUEUED", downloadable: false }))).toBe("Waiting to start");
  });

  it("keeps expired apart from discarded, and both from failed", () => {
    // Three ways to have no file, and they call for different things: request
    // it again, request it again, and look at why it broke.
    expect(situation(row({ expired: true, downloadable: false }))).toContain("has gone");
    expect(situation(row({ downloadable: false }))).toContain("discarded");
    expect(situation(row({ status: "FAILED", downloadable: false }))).toBe("Failed");
  });

  it("says plainly when there is a file", () => {
    expect(situation(row({}))).toBe("Ready to download");
  });

  it("colours only what a reader has to act on or can take away", () => {
    // A list where every line is coloured is a list where the colour says
    // nothing (§64).
    expect(tone(row({}))).toBe("success");
    expect(tone(row({ status: "FAILED", downloadable: false }))).toBe("error");
    expect(tone(row({ status: "QUEUED", stalled: true, downloadable: false }))).toBe("warning");
    expect(tone(row({ status: "CANCELLED", downloadable: false }))).toBeUndefined();
    expect(tone(row({ expired: true, downloadable: false }))).toBeUndefined();
  });
});

describe("what to offer for a query of a given size", () => {
  it("offers the immediate download when it is small enough", () => {
    expect(advice(estimateOf({ rows: 1284 }))).toContain("small enough to download");
  });

  it("explains why a large one becomes a background export", () => {
    // Not merely "queued": the reason is the size, and saying so is what stops
    // it reading as an arbitrary extra step.
    const text = advice(estimateOf({ rows: 184_203, can_stream: false }));
    expect(text).toContain("184,203");
    expect(text).toContain("background export");
  });

  it("refuses above the installation's own ceiling, with the number", () => {
    const text = advice(
      estimateOf({ rows: 900_000, can_stream: false, can_queue: false, too_large: true }),
    );
    expect(text).toContain("100,000");
    expect(text).toContain("Narrow the query");
  });

  it("says so when nothing matches, rather than offering an empty file", () => {
    expect(advice(estimateOf({ rows: 0 }))).toBe("Nothing matches this query yet.");
  });
});

describe("the list", () => {
  it("says where each export stands, in words", async () => {
    withPermissions();
    render();

    const table = await screen.findByTestId("exports-table");
    await waitFor(() =>
      expect(within(table).getByText("Ready to download")).toBeInTheDocument(),
    );
    expect(within(table).getByText("Being produced")).toBeInTheDocument();
    expect(within(table).getByText(/nothing is going to pick it up/)).toBeInTheDocument();
  });

  it("leads with the stalled ones, because nothing else will deal with them", async () => {
    withPermissions();
    render();

    // The notice exists because the situation is the platform's own doing: the
    // work runs in the API process and a restart loses it.
    const notice = await screen.findByTestId("stalled-notice");
    expect(notice).toHaveTextContent("One export stopped without finishing");
    expect(notice).toHaveTextContent(/restart/);
  });

  it("offers a download only where there is a file", async () => {
    withPermissions();
    render();

    await screen.findByTestId("exports-table");
    expect(await screen.findByTestId("download-EXP-000101")).toBeInTheDocument();
    // Expired, failed and stalled rows get the action that can actually help.
    expect(screen.getByTestId("again-EXP-000105")).toBeInTheDocument();
    expect(screen.getByTestId("again-EXP-000103")).toBeInTheDocument();
    expect(screen.getByTestId("again-EXP-000104")).toBeInTheDocument();
    expect(screen.queryByTestId("download-EXP-000105")).not.toBeInTheDocument();
  });

  it("shows the row count of the file, and progress only while there is none", async () => {
    withPermissions();
    render();

    const table = await screen.findByTestId("exports-table");
    await waitFor(() => expect(within(table).getByText("1,284")).toBeInTheDocument());
    // A number for a file nobody has written is the defect this page was built
    // out of, so a running export shows progress instead.
    expect(table.querySelector(".nu-exp-progress")).not.toBeNull();
  });

  it("cannot discard something still being produced", async () => {
    withPermissions();
    render();

    await screen.findByTestId("exports-table");
    expect(await screen.findByTestId("discard-EXP-000102")).toBeDisabled();
    expect(screen.getByTestId("discard-EXP-000101")).toBeEnabled();
  });

  it("counts the statuses for the filter, from the catalogue", async () => {
    withPermissions();
    render();

    // The counts are of the whole list, not of what is on screen (§71).
    const filter = await screen.findByText(/^All \(5\)$/);
    expect(filter).toBeInTheDocument();
  });
});
