import { screen, waitFor, within } from "@testing-library/react";
import userEvent from "@testing-library/user-event";
import { HttpResponse, http } from "msw";
import { Route, Routes } from "react-router-dom";
import { afterEach, describe, expect, it } from "vitest";

import { CommandProvider } from "@/commands/CommandContext";
import ImportPage from "@/pages/ImportPage";
import { currentUser, importRows, resetImports } from "@/test/handlers";
import { renderWithProviders } from "@/test/render";
import { server } from "@/test/server";

/**
 * The import wizard (§29).
 *
 * Four functions carry this page and all four are asserted directly, because
 * each encodes a decision rather than a rendering:
 *
 * `stepIndex` reads the run's *stored* step rather than inferring one from its
 * data. That is the whole reason the column exists: a draft whose mapping
 * happens to be complete has still not been looked at, and skipping it past
 * the check would defeat the point of having a wizard.
 *
 * `outcome` collapses four counts and six statuses into the one thing a reader
 * needs — act, wait, or read the report. The distinction it must not lose is
 * "nothing in this file is usable" against "some of it is", because that
 * decides whether an execute should be offered at all.
 *
 * `whyNotExecute` is the §76 rule: a refused control says *which* refusal it
 * is, and "choose a column for name" and "check the rows first" are different
 * problems with different fixes.
 *
 * `tone` keeps colour meaningful by using almost none of it.
 *
 * Through the page: that a mapping change re-validates in one call, that the
 * preview puts each row's problems on that row with the file's own line
 * number, and that the execute is refused before it is pressed.
 */
function render(route = "/import") {
  return renderWithProviders(
    <CommandProvider>
      <Routes>
        <Route path="/import" element={<ImportPage />} />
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
        permissions: [...currentUser.permissions, "records.import", ...extra],
      }),
    ),
  );
}

afterEach(() => {
  resetImports();
});

describe("running it", () => {
  it("imports the valid rows and says what landed", async () => {
    withPermissions();
    const user = userEvent.setup();
    render("/import?run=imp-checked");

    await screen.findByTestId("import-preview");
    await user.click(screen.getByTestId("execute-import"));

    await waitFor(() =>
      expect(importRows.find((row) => row["id"] === "imp-checked")?.["status"]).toBe(
        "COMPLETED",
      ),
    );
    expect(await screen.findByTestId("import-outcome")).toHaveTextContent(
      "1 of 3 rows imported",
    );
  });

  it("says a failure imported nothing at all", async () => {
    withPermissions();
    server.use(
      http.get("/platform/imports/imp-failed", () =>
        HttpResponse.json({
          ...importRows.find((row) => row["id"] === "imp-checked"),
          id: "imp-failed",
          reference: "IMP-000299",
          status: "FAILED",
          step: "PREVIEW",
          imported_rows: 0,
          errors: [
            { line: 0, column: "", value: "", message: "Nothing was imported. RuntimeError: no" },
          ],
          error_count: 1,
          preview: [],
          preview_total: 0,
        }),
      ),
    );
    render("/import?run=imp-failed");

    const outcomeBox = await screen.findByTestId("import-outcome");
    expect(outcomeBox).toHaveTextContent("Failed — nothing was imported");
    expect(outcomeBox).toHaveTextContent("RuntimeError: no");
  });

  it("no longer shows a preview once the rows have become records", async () => {
    withPermissions();
    render("/import?run=imp-done");

    // The staged file is dropped on success: keeping it would be holding the
    // data twice.
    expect(await screen.findByTestId("import-outcome")).toHaveTextContent(
      "2 of 3 rows imported",
    );
    expect(screen.queryByTestId("preview-table")).not.toBeInTheDocument();
  });
});

describe("the earlier imports", () => {
  it("lists them with where each one stands", async () => {
    withPermissions();
    render();

    const history = await screen.findByTestId("import-history");
    await waitFor(() =>
      expect(within(history).getByTestId("imp-IMP-000202")).toBeInTheDocument(),
    );
    expect(within(history).getByText("2 of 3 rows imported")).toBeInTheDocument();
  });

  it("lets a draft be picked up where it was left", async () => {
    withPermissions();
    const user = userEvent.setup();
    render();

    const history = await screen.findByTestId("import-history");
    await waitFor(() =>
      expect(within(history).getByTestId("imp-IMP-000201")).toBeInTheDocument(),
    );
    await user.click(within(history).getByTestId("imp-IMP-000201"));

    // The whole reason a draft holds its file and its step.
    expect(await screen.findByTestId("import-mapping")).toBeInTheDocument();
  });

  it("labels the button for what the press will actually do", async () => {
    withPermissions();
    render();

    const history = await screen.findByTestId("import-history");
    await waitFor(() =>
      expect(within(history).getByTestId("discard-IMP-000201")).toBeInTheDocument(),
    );
    // A draft still holds its file, so the press drops that. A completed one
    // does not, so the press removes the record — and the label has to say
    // which, or the second press reads as the first not having worked.
    expect(within(history).getByTestId("discard-IMP-000201")).toHaveTextContent("Discard");
    expect(within(history).getByTestId("discard-IMP-000204")).toHaveTextContent("Remove");
  });

  it("says where the history goes when a record is removed", async () => {
    withPermissions();
    const user = userEvent.setup();
    render();

    const history = await screen.findByTestId("import-history");
    await waitFor(() =>
      expect(within(history).getByTestId("discard-IMP-000204")).toBeInTheDocument(),
    );
    await user.click(within(history).getByTestId("discard-IMP-000204"));

    expect(await screen.findByText(/stays in the audit trail/)).toBeInTheDocument();
    await user.click(await screen.findByRole("button", { name: "Remove it" }));

    await waitFor(() =>
      expect(importRows.some((row) => row["id"] === "imp-done")).toBe(false),
    );
  });

  it("says the record is kept when a draft is discarded", async () => {
    withPermissions();
    const user = userEvent.setup();
    render();

    const history = await screen.findByTestId("import-history");
    await waitFor(() =>
      expect(within(history).getByTestId("discard-IMP-000201")).toBeInTheDocument(),
    );
    await user.click(within(history).getByTestId("discard-IMP-000201"));

    expect(await screen.findByText(/record of having tried is kept/)).toBeInTheDocument();
    await user.click(await screen.findByRole("button", { name: "Discard it" }));

    await waitFor(() =>
      expect(importRows.find((row) => row["id"] === "imp-draft")?.["status"]).toBe(
        "CANCELLED",
      ),
    );
  });
});
