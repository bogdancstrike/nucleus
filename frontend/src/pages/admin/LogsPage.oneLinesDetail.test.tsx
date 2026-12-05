import { screen, waitFor, within } from "@testing-library/react";
import userEvent from "@testing-library/user-event";
import { HttpResponse, http } from "msw";
import { Route, Routes } from "react-router-dom";
import { afterEach, describe, expect, it } from "vitest";

import { CommandProvider } from "@/commands/CommandContext";
import LogsPage from "@/pages/admin/LogsPage";
import { currentUser, logRows, resetLogs } from "@/test/handlers";
import { renderWithProviders } from "@/test/render";
import { server } from "@/test/server";

/**
 * The system log viewer (§22).
 *
 * Two pure rules are stated exactly — the tone a level earns and the name a
 * duration earns — and the rest is asserted through the page, because the
 * behaviours that matter are behaviours: that the level strip is a severity
 * *floor* rather than a set of toggles, that a line opens onto its whole
 * request, and that the live tail can be paused and resumed without repeating
 * a line or missing one.
 */
function render(route = "/admin/logs") {
  return renderWithProviders(
    <CommandProvider>
      <Routes>
        <Route path="/admin/logs" element={<LogsPage />} />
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
        permissions: [...currentUser.permissions, "logs.view", ...extra],
      }),
    ),
  );
}

afterEach(() => {
  resetLogs();
});

describe("one line's detail", () => {
  it("opens onto the request, its context and its stack trace", async () => {
    withPermissions();
    const user = userEvent.setup();
    render();

    const table = await screen.findByTestId("log-table");
    await waitFor(() => expect(within(table).getByText(/order → 500/)).toBeInTheDocument());
    await user.click(within(table).getByText(/order → 500/));

    expect(await screen.findByTestId("line-context")).toHaveTextContent("/api/me");
    expect(screen.getByTestId("line-trace")).toHaveTextContent("Traceback");
  });

  it("carries the other lines from the same request", async () => {
    withPermissions();
    const user = userEvent.setup();
    render();

    const table = await screen.findByTestId("log-table");
    await waitFor(() => expect(within(table).getByText(/order → 500/)).toBeInTheDocument());
    await user.click(within(table).getByText(/order → 500/));

    // One failure is rarely one line, and the sibling is the half that says
    // what was being attempted.
    const related = await screen.findByTestId("line-related");
    expect(within(related).getByText(/order → in/)).toBeInTheDocument();
  });

  it("says so plainly when a line belongs to no request", async () => {
    withPermissions();
    const user = userEvent.setup();
    // A line with no correlation id, which must not be "related" to every
    // other line that also has none.
    logRows.push({
      ...logRows[0]!,
      id: "log-orphan",
      correlation_id: null,
      message: "a line from nowhere",
      logged_at: "2026-09-08T11:00:00Z",
      has_stack_trace: false,
    });
    render();

    const table = await screen.findByTestId("log-table");
    await waitFor(() =>
      expect(within(table).getByText("a line from nowhere")).toBeInTheDocument(),
    );
    await user.click(within(table).getByText("a line from nowhere"));

    expect(
      await screen.findByText(/carries no correlation id/),
    ).toBeInTheDocument();
  });

  it("walks from one line to a sibling without closing the pane", async () => {
    withPermissions();
    const user = userEvent.setup();
    render();

    const table = await screen.findByTestId("log-table");
    await waitFor(() => expect(within(table).getByText(/order → 500/)).toBeInTheDocument());
    await user.click(within(table).getByText(/order → 500/));

    const related = await screen.findByTestId("line-related");
    await user.click(within(related).getByText(/order → in/));

    // The pane is now showing the sibling, whose own siblings include the one
    // we came from.
    await waitFor(() =>
      expect(screen.getByTestId("line-related")).toHaveTextContent("order → 500"),
    );
  });
});

describe("the live tail", () => {
  it("starts paused, because a page that moves while you read it is unreadable", async () => {
    withPermissions();
    render();

    await screen.findByTestId("log-table");
    expect(screen.getByTestId("toggle-live")).toHaveTextContent("Live");
    expect(screen.queryByTestId("live-banner")).not.toBeInTheDocument();
  });

  it("says it is following, and how much has arrived", async () => {
    withPermissions();
    const user = userEvent.setup();
    render();

    await screen.findByTestId("log-table");
    await user.click(screen.getByTestId("toggle-live"));

    const banner = await screen.findByTestId("live-banner");
    await waitFor(() => expect(banner).toHaveTextContent(/lines since you started/));
    expect(screen.getByTestId("toggle-live")).toHaveTextContent("Pause");
  });

  it("never shows the same line twice", async () => {
    withPermissions();
    const user = userEvent.setup();
    render();

    await screen.findByTestId("log-table");
    await user.click(screen.getByTestId("toggle-live"));

    const table = await screen.findByTestId("log-table");
    await waitFor(() =>
      expect(within(table).getByText(/cache miss for dashboard/)).toBeInTheDocument(),
    );
    // The tail's cursor is what makes this hold: a poll that asked for
    // everything each time would double the table every few seconds.
    expect(within(table).getAllByText(/cache miss for dashboard/)).toHaveLength(1);
  });

  it("hides the pager while following, because the stream has no page 2", async () => {
    withPermissions();
    const user = userEvent.setup();
    render();

    await screen.findByTestId("log-table");
    expect(screen.getByText(/lines$/)).toBeInTheDocument();

    await user.click(screen.getByTestId("toggle-live"));
    await screen.findByTestId("live-banner");
    await waitFor(() => expect(screen.queryByText(/^\d+ lines$/)).not.toBeInTheDocument());
  });
});

describe("applying the retention policy", () => {
  it("is not offered to a reader who may not change the bound (§76)", async () => {
    withPermissions();
    render();

    await screen.findByTestId("log-table");
    // Absent rather than disabled: the button belongs to whoever owns the
    // setting, and this reader has `logs.view` alone.
    expect(screen.queryByTestId("prune-logs")).not.toBeInTheDocument();
  });

  it("is offered to somebody who owns it, and says what it will do", async () => {
    withPermissions("settings.manage");
    const user = userEvent.setup();
    render();

    await screen.findByTestId("log-table");
    await user.click(await screen.findByTestId("prune-logs"));

    // The bound is named before it is applied, and named as the *setting*.
    expect(await screen.findByText(/older than 30 days/)).toBeInTheDocument();
    expect(screen.getByText(/not a choice made here/)).toBeInTheDocument();
  });
});
