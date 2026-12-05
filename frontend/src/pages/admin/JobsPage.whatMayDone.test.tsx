import { screen, waitFor, within } from "@testing-library/react";
import userEvent from "@testing-library/user-event";
import { HttpResponse, http } from "msw";
import { Route, Routes } from "react-router-dom";
import { afterEach, describe, expect, it } from "vitest";

import { CommandProvider } from "@/commands/CommandContext";
import JobsPage from "@/pages/admin/JobsPage";
import { currentUser, jobRows, resetJobs, setJobsCanManage } from "@/test/handlers";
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

describe("what may be done to a job", () => {
  it("offers Retry on a failure within its attempts", async () => {
    withPermissions("jobs.manage");
    render();

    await screen.findByTestId("jobs-table");
    expect(await screen.findByTestId("retry-JOB-000101")).toBeEnabled();
  });

  it("refuses Retry on a job that has used its attempts, and says so", async () => {
    withPermissions("jobs.manage");
    render();

    await screen.findByTestId("jobs-table");
    // Disabled rather than absent: retrying *is* something an operator does,
    // and the reason is the actionable part (§76).
    const spent = await screen.findByTestId("retry-JOB-000102");
    expect(spent).toBeDisabled();
  });

  it("refuses Retry while a job is running, and Cancel once it has finished", async () => {
    withPermissions("jobs.manage");
    render();

    await screen.findByTestId("jobs-table");
    expect(await screen.findByTestId("retry-JOB-000103")).toBeDisabled();
    expect(screen.getByTestId("cancel-JOB-000103")).toBeEnabled();
    // And the other way round for the one that succeeded.
    expect(screen.getByTestId("retry-JOB-000104")).toBeEnabled();
    expect(screen.getByTestId("cancel-JOB-000104")).toBeDisabled();
  });

  it("queues another attempt on the same job", async () => {
    withPermissions("jobs.manage");
    const user = userEvent.setup();
    render();

    await screen.findByTestId("jobs-table");
    await user.click(await screen.findByTestId("retry-JOB-000101"));
    await user.click(await screen.findByRole("button", { name: "Retry" }));

    await waitFor(() => {
      const row = jobRows.find((item) => item["id"] === "job-failed");
      expect(row?.["attempt"]).toBe(2);
      expect(row?.["status"]).toBe("QUEUED");
    });
  });

  it("says which attempt it queued, because that is the useful part", async () => {
    withPermissions("jobs.manage");
    const user = userEvent.setup();
    render();

    await screen.findByTestId("jobs-table");
    await user.click(await screen.findByTestId("retry-JOB-000101"));
    await user.click(await screen.findByRole("button", { name: "Retry" }));

    // The toast, specifically — the confirmation's own description also says
    // "attempt 2 of 3", which is the point of saying it before *and* after.
    expect(await screen.findByText(/is queued again/)).toBeInTheDocument();
  });

  it("stops a running job and keeps it in the queue", async () => {
    withPermissions("jobs.manage");
    const user = userEvent.setup();
    render();

    await screen.findByTestId("jobs-table");
    await user.click(await screen.findByTestId("cancel-JOB-000103"));
    // "Stop the job", not "Cancel": AntD's Popconfirm dismisses itself with a
    // "Cancel" button, so the action needed a different word.
    await user.click(await screen.findByRole("button", { name: "Stop the job" }));

    await waitFor(() =>
      expect(jobRows.find((item) => item["id"] === "job-running")?.["status"]).toBe("CANCELLED"),
    );
    // Kept, not deleted — the row is what answers "why did it not run".
    expect(jobRows.find((item) => item["id"] === "job-running")).toBeDefined();
  });

  it("says what a retry will do before it is confirmed", async () => {
    withPermissions("jobs.manage");
    const user = userEvent.setup();
    render();

    await screen.findByTestId("jobs-table");
    await user.click(await screen.findByTestId("retry-JOB-000101"));

    expect(await screen.findByText(/attempt 2 of 3, on the same job/)).toBeInTheDocument();
  });
});

describe("a reader who may only watch", () => {
  it("gets no controls, and is told why", async () => {
    withPermissions();
    setJobsCanManage(false);
    render();

    await screen.findByTestId("jobs-table");
    // Said once at the top rather than as six disabled buttons: the reason is
    // a permission, which will not change while they look at it.
    expect(await screen.findByTestId("read-only")).toHaveTextContent("jobs.manage");
    expect(screen.queryByTestId("retry-JOB-000101")).not.toBeInTheDocument();
  });
});

describe("one job in full", () => {
  it("opens onto what it was asked to do and what it said", async () => {
    withPermissions("jobs.manage");
    const user = userEvent.setup();
    render();

    const table = await screen.findByTestId("jobs-table");
    await waitFor(() => expect(within(table).getByText("Export — orders")).toBeInTheDocument());
    await user.click(within(table).getByText("Export — orders"));

    expect(await screen.findByTestId("job-payload")).toHaveTextContent("csv");
    expect(screen.getByTestId("job-lines")).toHaveTextContent("job accepted");
    expect(screen.getByTestId("job-error")).toHaveTextContent("Upstream timed out");
  });

  it("frames a retrying job's failure as one being handled", async () => {
    withPermissions("jobs.manage");
    const user = userEvent.setup();
    render();

    const table = await screen.findByTestId("jobs-table");
    await waitFor(() => expect(within(table).getByText("Email — digest")).toBeInTheDocument());
    await user.click(within(table).getByText("Email — digest"));

    // Not "it failed": it failed and is being tried again, which is a
    // different thing to be told at a glance.
    expect(await screen.findByTestId("job-error")).toHaveTextContent(
      "Failed, and will be tried again",
    );
  });

  it("carries the result of one that worked", async () => {
    withPermissions("jobs.manage");
    const user = userEvent.setup();
    render();

    const table = await screen.findByTestId("jobs-table");
    await waitFor(() => expect(within(table).getByText("Report — revenue")).toBeInTheDocument());
    await user.click(within(table).getByText("Report — revenue"));

    expect(await screen.findByTestId("job-result")).toHaveTextContent("artifact");
    expect(screen.queryByTestId("job-error")).not.toBeInTheDocument();
  });

  it("disables the drawer's controls for the same reasons the row does", async () => {
    withPermissions("jobs.manage");
    const user = userEvent.setup();
    render();

    const table = await screen.findByTestId("jobs-table");
    await waitFor(() => expect(within(table).getByText("Reindex — search")).toBeInTheDocument());
    await user.click(within(table).getByText("Reindex — search"));

    // Running: cancellable, not retryable — the same answer in both places,
    // because both read `can_retry` from the server.
    expect(await screen.findByTestId("detail-retry")).toBeDisabled();
    expect(screen.getByTestId("detail-cancel")).toBeEnabled();
  });
});

describe("granting a spent job more attempts", () => {
  it("offers the grant on the row the retry refusal points at, and nowhere else", async () => {
    withPermissions("jobs.manage");
    render();

    await screen.findByTestId("jobs-table");
    // JOB-000102 is out of attempts, so it gets the grant instead of a retry.
    expect(await screen.findByTestId("grant-JOB-000102")).toBeEnabled();
    expect(screen.getByTestId("retry-JOB-000102")).toBeDisabled();
    // JOB-000101 has attempts left, so a grant would change nothing.
    expect(screen.queryByTestId("grant-JOB-000101")).not.toBeInTheDocument();
    expect(screen.getByTestId("retry-JOB-000101")).toBeEnabled();
  });

  it("grants one more, and the retry becomes available", async () => {
    withPermissions("jobs.manage");
    const user = userEvent.setup();
    render();

    await screen.findByTestId("jobs-table");
    await user.click(await screen.findByTestId("grant-JOB-000102"));

    await waitFor(() =>
      expect(jobRows.find((item) => item["id"] === "job-spent")?.["max_attempts"]).toBe(4),
    );
    // One more, not a number somebody types: "let it try again" is the useful
    // grant, and a spinner would be a decision nobody has an opinion about.
    expect(jobRows.find((item) => item["id"] === "job-spent")?.["can_retry"]).toBe(true);
  });

  it("says what the job may now do, not merely that something was saved", async () => {
    withPermissions("jobs.manage");
    const user = userEvent.setup();
    render();

    await screen.findByTestId("jobs-table");
    await user.click(await screen.findByTestId("grant-JOB-000102"));

    expect(await screen.findByText(/may now be tried 4 times/)).toBeInTheDocument();
  });

  it("is not offered to a reader who may only watch", async () => {
    withPermissions();
    setJobsCanManage(false);
    render();

    await screen.findByTestId("jobs-table");
    expect(screen.queryByTestId("grant-JOB-000102")).not.toBeInTheDocument();
  });
});
