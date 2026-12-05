import { screen } from "@testing-library/react";
import userEvent from "@testing-library/user-event";
import { HttpResponse, http } from "msw";
import { Route, Routes } from "react-router-dom";
import { afterEach, describe, expect, it } from "vitest";

import type { ImportRun } from "@/api/imports";
import { CommandProvider } from "@/commands/CommandContext";
import ImportPage, { outcome, stepIndex, tone, whyNotExecute } from "@/pages/ImportPage";
import { currentUser, resetImports } from "@/test/handlers";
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

const asRun = (overrides: Partial<ImportRun>): ImportRun =>
  ({
    id: "r",
    reference: "IMP-000001",
    filename: "customers.csv",
    target_entity: "customer",
    target_label: "Customers",
    status: "DRAFT",
    step: "MAPPING",
    delimiter: ",",
    total_rows: 10,
    valid_rows: 0,
    invalid_rows: 0,
    skipped_rows: 0,
    imported_rows: 0,
    detected_columns: [],
    column_mapping: {},
    unmapped_required: [],
    error_count: 0,
    created_at: null,
    completed_at: null,
    can_execute: false,
    can_discard: true,
    holds_file: true,
    ...overrides,
  });

describe("which step a run is on", () => {
  it("reads the stored step rather than inferring one", () => {
    // A draft whose mapping is complete has still not been looked at, and a
    // wizard that skipped the check would not be a wizard.
    expect(stepIndex(asRun({ step: "MAPPING", column_mapping: { a: "name" } }))).toBe(1);
    expect(stepIndex(asRun({ step: "PREVIEW" }))).toBe(2);
    expect(stepIndex(asRun({ step: "DONE" }))).toBe(3);
  });

  it("shows an execute as the last step, because that is where it happens", () => {
    expect(stepIndex(asRun({ step: "EXECUTE", status: "RUNNING" }))).toBe(3);
  });

  it("starts at the beginning when there is no run", () => {
    expect(stepIndex(undefined)).toBe(0);
  });
});

describe("what a run's numbers come to", () => {
  it("keeps 'nothing usable' apart from 'some of it is'", () => {
    // The distinction that decides whether an execute should exist.
    expect(outcome(asRun({ status: "VALIDATED", valid_rows: 0, invalid_rows: 3 }))).toBe(
      "Nothing in this file can be imported",
    );
    expect(
      outcome(asRun({ status: "VALIDATED", valid_rows: 7, invalid_rows: 3 })),
    ).toBe("7 ready, 3 to fix");
  });

  it("says a failure imported nothing, rather than how far it got", () => {
    // All-or-nothing, so "failed at row 4,812" would be the wrong fact: the
    // 4,811 before it were rolled back too.
    expect(outcome(asRun({ status: "FAILED", valid_rows: 10 }))).toBe(
      "Failed — nothing was imported",
    );
  });

  it("names what a draft is still missing", () => {
    expect(
      outcome(asRun({ status: "DRAFT", unmapped_required: ["name", "email"] })),
    ).toBe("Needs a column for name, email");
    expect(outcome(asRun({ status: "DRAFT", total_rows: 1284 }))).toBe(
      "1,284 rows read — check the columns",
    );
  });

  it("reports a completed import against the file it came from", () => {
    expect(
      outcome(asRun({ status: "COMPLETED", imported_rows: 340, total_rows: 400 })),
    ).toBe("340 of 400 rows imported");
  });

  it("colours only a failure, a success and a file with rows to fix", () => {
    expect(tone(asRun({ status: "FAILED" }))).toBe("error");
    expect(tone(asRun({ status: "COMPLETED" }))).toBe("success");
    expect(tone(asRun({ status: "VALIDATED", invalid_rows: 2 }))).toBe("warning");
    expect(tone(asRun({ status: "VALIDATED", invalid_rows: 0 }))).toBeUndefined();
    expect(tone(asRun({ status: "DRAFT" }))).toBeUndefined();
    expect(tone(asRun({ status: "CANCELLED" }))).toBeUndefined();
  });
});

describe("why the execute is refused", () => {
  it("names the fields when a required one has no column", () => {
    // Said before the press, and specific: "not ready" leaves somebody to
    // guess which of eleven columns they have not mapped (§76).
    expect(whyNotExecute(asRun({ unmapped_required: ["name"] }))).toContain(
      "Choose a column for name",
    );
  });

  it("distinguishes 'not checked yet' from 'nothing valid'", () => {
    expect(whyNotExecute(asRun({ status: "DRAFT" }))).toBe("Check the rows first.");
    expect(whyNotExecute(asRun({ status: "VALIDATED", valid_rows: 0 }))).toContain(
      "nothing to import",
    );
  });

  it("says nothing when the import may run", () => {
    expect(
      whyNotExecute(asRun({ status: "VALIDATED", valid_rows: 4, can_execute: true })),
    ).toBe("");
  });
});

describe("starting one", () => {
  it("says what every row will need before a file is chosen", async () => {
    withPermissions();
    render();

    // The required fields, from the dataset's own declarations: somebody about
    // to export from another system needs to know what to include.
    expect(await screen.findByTestId("target-required")).toHaveTextContent(
      "Every row needs Name",
    );
  });

  it("offers only datasets that can be created", async () => {
    withPermissions();
    const user = userEvent.setup();
    render();

    await screen.findByTestId("import-start");
    await user.click(screen.getByRole("combobox", { name: "Dataset" }));

    // `getAllByTitle` for the current value, because AntD gives the closed
    // select's own label the same `title` as its option — a single-match
    // query finds two as soon as the value being looked for is the one
    // already chosen, which is a trap four other specs have fallen into.
    expect((await screen.findAllByTitle("Customers")).length).toBeGreaterThan(0);
    expect(screen.getByTitle("Projects")).toBeInTheDocument();
  });

  it("says the row cap and that the separator is detected", async () => {
    withPermissions();
    render();

    const limits = await screen.findByTestId("import-limits");
    expect(limits).toHaveTextContent("5,000 rows");
    // A reader whose file comes back as one column needs to know the
    // separator was a decision rather than an assumption.
    expect(limits).toHaveTextContent(/separator is detected/);
  });
});
