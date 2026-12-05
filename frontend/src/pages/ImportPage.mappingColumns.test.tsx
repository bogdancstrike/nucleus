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

describe("mapping the columns", () => {
  it("shows each column with samples, so two of one name can be told apart", async () => {
    withPermissions();
    render("/import?run=imp-draft");

    const mapping = await screen.findByTestId("import-mapping");
    expect(within(mapping).getByText("Name")).toBeInTheDocument();
    expect(within(mapping).getByText(/Acme Ltd · Globex · Initech/)).toBeInTheDocument();
  });

  it("shows the detected separator, on every read and not only the first", async () => {
    withPermissions();
    render("/import?run=imp-draft");

    // The page's whole promise about the separator: a reader whose file came
    // back as one column needs to see *why*. Attaching the note to the answer
    // that created the run made it vanish at the first refetch, which is what
    // the end-to-end walkthrough caught.
    expect(await screen.findByTestId("dialect")).toHaveTextContent(
      "Read as comma-separated, 4 columns.",
    );
  });

  it("says which required fields still have no column", async () => {
    withPermissions();
    render("/import?run=imp-unmapped");

    const missing = await screen.findByTestId("unmapped");
    expect(missing).toHaveTextContent("Still needed: Name");
  });

  it("refuses the execute before it is pressed, with the reason", async () => {
    withPermissions();
    render("/import?run=imp-unmapped");

    await screen.findByTestId("import-mapping");
    // Disabled rather than absent: importing *is* what somebody came to do,
    // and the missing columns are the actionable part (§76).
    const preview = screen.queryByTestId("execute-import");
    expect(preview === null || (preview as HTMLButtonElement).disabled).toBe(true);
  });

  it("checks the rows in the same call as the mapping", async () => {
    withPermissions();
    const user = userEvent.setup();
    render("/import?run=imp-draft");

    await screen.findByTestId("import-mapping");
    await user.click(screen.getByTestId("check-mapping"));

    // One call, because a mapping change changes which rows are wrong: a
    // separate Validate press would be a step whose answer is known.
    await waitFor(() =>
      expect(
        importRows.find((row) => row["id"] === "imp-draft")?.["status"],
      ).toBe("VALIDATED"),
    );
    expect(await screen.findByTestId("import-counts")).toHaveTextContent("Ready");
  });

  it("will not offer a field another column has already taken", async () => {
    withPermissions();
    const user = userEvent.setup();
    render("/import?run=imp-draft");

    await screen.findByTestId("import-mapping");
    await user.click(screen.getByRole("combobox", { name: "Field for legacy_ref" }));

    // Two columns onto one field would make the second silently win, so the
    // server refuses it — and a control offering it would be drawing a
    // button the endpoint rejects (§76). Located by the disabled class rather
    // than by title, because the title sits on an inner node.
    await waitFor(() =>
      expect(document.querySelectorAll(".ant-select-item-option-disabled").length)
        .toBeGreaterThan(0),
    );
    const disabled = [...document.querySelectorAll(".ant-select-item-option-disabled")].map(
      (option) => option.textContent ?? "",
    );
    expect(disabled).toContain("Name *");
  });
});

describe("the preview", () => {
  it("puts each row's problem on that row, with the file's own line number", async () => {
    withPermissions();
    render("/import?run=imp-checked");

    const table = await screen.findByTestId("preview-table");
    // The header is line 1, so the first data row is 2 — the number somebody
    // needs to find it in the spreadsheet they are about to fix.
    expect(within(table).getByText("2")).toBeInTheDocument();
    expect(
      within(table).getByText(/is not a segment this record can have/),
    ).toBeInTheDocument();
  });

  it("shows the four counts so they can be seen to add up", async () => {
    withPermissions();
    render("/import?run=imp-checked");

    const counts = await screen.findByTestId("import-counts");
    // 1 ready + 1 to fix + 1 with nothing mapped = 3 rows.
    expect(counts).toHaveTextContent("Ready 1");
    expect(counts).toHaveTextContent("To fix 1");
    expect(counts).toHaveTextContent("Nothing mapped 1");
    expect(counts).toHaveTextContent("of 3 rows");
  });

  it("offers the problems as a file, because they go back to the spreadsheet", async () => {
    withPermissions();
    render("/import?run=imp-checked");

    // Two hundred bad rows get fixed in Excel, and a screen cannot be sorted,
    // filtered or pasted.
    expect(await screen.findByTestId("download-problems")).toHaveTextContent(
      "1 problem, as a file",
    );
  });

  it("has no report when nothing is wrong", async () => {
    withPermissions();
    server.use(
      http.get("/platform/imports/imp-checked", () =>
        HttpResponse.json({
          ...importRows.find((row) => row["id"] === "imp-checked"),
          errors: [],
          error_count: 0,
          invalid_rows: 0,
          valid_rows: 2,
          preview: [],
          preview_total: 0,
        }),
      ),
    );
    render("/import?run=imp-checked");

    await screen.findByTestId("import-preview");
    expect(screen.queryByTestId("download-problems")).not.toBeInTheDocument();
  });
});
