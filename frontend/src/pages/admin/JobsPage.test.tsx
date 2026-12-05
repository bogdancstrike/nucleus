import { screen, waitFor, within } from "@testing-library/react";
import userEvent from "@testing-library/user-event";
import { HttpResponse, http } from "msw";
import { Route, Routes } from "react-router-dom";
import { afterEach, describe, expect, it } from "vitest";

import type { Job } from "@/api/jobs";
import { CommandProvider } from "@/commands/CommandContext";
import JobsPage, { formatDuration, progressLabel, toneFor, whyNot } from "@/pages/admin/JobsPage";
import { currentUser, resetJobs, setJobsCanManage } from "@/test/handlers";
import { renderWithProviders } from "@/test/render";
import { server } from "@/test/server";

/**
 * The background job queue (§23).
 *
 * `whyNot` carries this page, so it is stated exactly: the whole §76 rule here
 * is that a refused control says *which* refusal it is, and the two reasons a
 * retry is unavailable are different problems with different fixes. The rest is
 * asserted through the page, because the behaviours that matter are the writes
 * and the refusals.
 */
function render(route = "/admin/jobs") {
  return renderWithProviders(
    <CommandProvider>
      <Routes>
        <Route path="/admin/jobs" element={<JobsPage />} />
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
        permissions: [...currentUser.permissions, "jobs.view", ...extra],
      }),
    ),
  );
}

afterEach(() => {
  resetJobs();
  setJobsCanManage(true);
});

const asJob = (overrides: Partial<Job>): Job =>
  ({
    status: "FAILED",
    // A kind this console owns, so a case that does not say otherwise is
    // testing the status and attempt rules rather than the kind rule (§30).
    kind: "REPORT",
    attempt: 1,
    max_attempts: 3,
    can_retry: true,
    can_cancel: false,
    can_allow_attempts: false,
    ...overrides,
  }) as Job;

describe("why a control is unavailable", () => {
  it("says nothing when the action is allowed", () => {
    expect(whyNot(asJob({ can_retry: true }), "retry")).toBeNull();
    expect(whyNot(asJob({ can_cancel: true }), "cancel")).toBeNull();
  });

  it("distinguishes 'still running' from 'out of attempts'", () => {
    // The whole point. A shared "not allowed" would have told an operator
    // neither thing, and the fixes are different: wait, versus raise the limit.
    expect(whyNot(asJob({ status: "RUNNING", can_retry: false }), "retry")).toContain(
      "has not finished",
    );
    expect(
      whyNot(asJob({ status: "FAILED", attempt: 3, max_attempts: 3, can_retry: false }), "retry"),
    ).toContain("All 3 attempts");
  });

  it("sends an export to the page that owns it, whatever its attempts say", () => {
    // Two screens must not give opposite answers about the same row: `/exports`
    // re-requests rather than retries, because the rows have moved on. Checked
    // *before* the attempt count, or somebody would be told to grant more
    // attempts — a fix that would change nothing here.
    const answer = whyNot(
      asJob({ kind: "EXPORT", status: "CANCELLED", can_retry: false }),
      "retry",
    );
    expect(answer).toContain("re-requested rather than retried");
    expect(answer).toContain("Exports page");

    // Even out of attempts, the kind is still the reason to give.
    expect(
      whyNot(
        asJob({
          kind: "EXPORT",
          attempt: 3,
          max_attempts: 3,
          can_retry: false,
          can_allow_attempts: true,
        }),
        "retry",
      ),
    ).toContain("re-requested");
  });

  it("points at the grant when one is possible, and does not when it is not", () => {
    // The refusal used to say "raise the limit" with no way to raise it — an
    // error message naming a fix the product did not offer. Now it says one
    // thing when the grant exists and another when the ceiling is reached.
    expect(
      whyNot(
        asJob({ attempt: 3, max_attempts: 3, can_retry: false, can_allow_attempts: true }),
        "retry",
      ),
    ).toContain("Grant it more");
    expect(
      whyNot(
        asJob({ attempt: 10, max_attempts: 10, can_retry: false, can_allow_attempts: false }),
        "retry",
      ),
    ).toContain("most one job may be granted");
  });

  it("names the state when there is nothing left to cancel", () => {
    expect(whyNot(asJob({ status: "SUCCEEDED", can_cancel: false }), "cancel")).toContain(
      "succeeded",
    );
  });

  it("explains why retrying a running job would be wrong, not merely that it is", () => {
    // "Would run it twice over the same records" is the fact that makes the
    // refusal reasonable rather than arbitrary.
    expect(whyNot(asJob({ status: "RUNNING", can_retry: false }), "retry")).toContain("twice");
  });
});

describe("how a job reads", () => {
  it("gives retrying its own tone, distinct from failed", () => {
    // "Failed and will be tried again" should not pull an operator's eye like
    // "failed and will not".
    expect(toneFor("FAILED")).toBe("error");
    expect(toneFor("RETRYING")).toBe("warning");
    expect(toneFor("SUCCEEDED")).toBe("success");
    expect(toneFor("RUNNING")).toBe("processing");
  });

  it("says the units, not just a percentage", () => {
    expect(progressLabel(asJob({ total_units: 100, processed_units: 40, failed_units: 0 }))).toBe(
      "40 of 100",
    );
    // A partial failure is the number that matters most, so it is said.
    expect(progressLabel(asJob({ total_units: 100, processed_units: 40, failed_units: 60 }))).toBe(
      "40 of 100, 60 failed",
    );
    // Nothing to count against: fall back to the percentage rather than "0 of 0".
    expect(progressLabel(asJob({ total_units: 0, progress: 55 }))).toBe("55%");
  });

  it("scales a duration to the unit that stays readable", () => {
    expect(formatDuration(420)).toBe("420 ms");
    expect(formatDuration(4200)).toBe("4.2 s");
    expect(formatDuration(91_000)).toBe("2 min");
    expect(formatDuration(5_400_000)).toBe("1.5 h");
  });
});

describe("the queue", () => {
  it("lists the jobs with their status and attempts", async () => {
    withPermissions("jobs.manage");
    render();

    const table = await screen.findByTestId("jobs-table");
    await waitFor(() => expect(within(table).getByText("Export — orders")).toBeInTheDocument());

    expect(within(table).getByText("Import — customers")).toBeInTheDocument();
    // The spent job's attempt count is on the face of the row.
    expect(within(table).getByText("attempt 3 of 3")).toBeInTheDocument();
  });

  it("offers every status, and refuses the empty ones (§76)", async () => {
    withPermissions();
    render();

    const strip = await screen.findByTestId("job-statuses");
    for (const status of ["QUEUED", "RUNNING", "RETRYING", "SUCCEEDED", "FAILED", "CANCELLED"]) {
      expect(within(strip).getByTestId(`job-status-${status}`)).toBeInTheDocument();
    }
    // The fixture has no cancelled job: offered, and disabled, so the reader
    // learns the status exists and that nothing is in it.
    expect(within(strip).getByTestId("job-status-CANCELLED")).toBeDisabled();
    expect(within(strip).getByTestId("job-status-FAILED")).toBeEnabled();
  });

  it("narrows to a status and leaves the counts alone (§71)", async () => {
    withPermissions();
    const user = userEvent.setup();
    render();

    const strip = await screen.findByTestId("job-statuses");
    const before = within(strip).getByTestId("job-status-FAILED").textContent;

    await user.click(within(strip).getByTestId("job-status-FAILED"));

    const table = await screen.findByTestId("jobs-table");
    await waitFor(() =>
      expect(within(table).queryByText("Reindex — search")).not.toBeInTheDocument(),
    );
    // The strip still describes the whole queue, not what is on screen.
    expect(within(strip).getByTestId("job-status-FAILED").textContent).toBe(before);
  });

  it("keeps the question in the address (§69)", async () => {
    withPermissions();
    render("/admin/jobs?status=RUNNING");

    const strip = await screen.findByTestId("job-statuses");
    expect(within(strip).getByTestId("job-status-RUNNING")).toHaveAttribute(
      "aria-pressed",
      "true",
    );
    const table = await screen.findByTestId("jobs-table");
    await waitFor(() =>
      expect(within(table).queryByText("Export — orders")).not.toBeInTheDocument(),
    );
  });

  it("finds a job by the error it reported", async () => {
    withPermissions();
    const user = userEvent.setup();
    render();

    await screen.findByTestId("jobs-table");
    await user.type(screen.getByLabelText("Search the queue"), "mail relay");

    await waitFor(() => expect(screen.queryByText("Export — orders")).not.toBeInTheDocument());
    expect(screen.getByText("Email — digest")).toBeInTheDocument();
  });
});
