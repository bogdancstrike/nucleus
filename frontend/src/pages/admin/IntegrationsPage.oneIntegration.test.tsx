import { screen, waitFor, within } from "@testing-library/react";
import userEvent from "@testing-library/user-event";
import { HttpResponse, http } from "msw";
import { Route, Routes } from "react-router-dom";
import { afterEach, describe, expect, it } from "vitest";

import { CommandProvider } from "@/commands/CommandContext";
import IntegrationsPage from "@/pages/admin/IntegrationsPage";
import { currentUser, integrationRows, resetIntegrations } from "@/test/handlers";
import { renderWithProviders } from "@/test/render";
import { server } from "@/test/server";

/**
 * Connected systems (§26).
 *
 * `situation` is where this page's whole argument lives, so it is asserted
 * directly: "switched on and working" and "switched on and failing" are two
 * different rows, and a single badge saying "error" would not tell a reader
 * whether anybody expects the thing to be running. That is the row somebody
 * has to act on, and losing it is the failure mode this screen exists to
 * avoid.
 *
 * The other claim worth pinning: a check must never say it reached the
 * provider, because in this template it never does.
 */
function render(route = "/admin/integrations") {
  return renderWithProviders(
    <CommandProvider>
      <Routes>
        <Route path="/admin/integrations" element={<IntegrationsPage />} />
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
        permissions: [...currentUser.permissions, "integrations.manage", ...extra],
      }),
    ),
  );
}

afterEach(() => {
  resetIntegrations();
});

describe("one integration", () => {
  it("shows a secret as set, never shown", async () => {
    withPermissions();
    const user = userEvent.setup();
    render();

    const table = await screen.findByTestId("integrations-table");
    await waitFor(() => expect(within(table).getByTestId("int-slack")).toBeInTheDocument());
    await user.click(within(table).getByTestId("int-slack"));

    const field = await screen.findByTestId("setting-secret_ref");
    // Empty with a placeholder asking for a replacement — the value is not
    // there to be read, and never was.
    expect(field).toHaveValue("");
    expect(field).toHaveAttribute("placeholder", expect.stringContaining("type to replace"));
    // And the non-sensitive setting is shown, or the screen would be useless.
    expect(screen.getByTestId("setting-base_url")).toHaveValue("https://api.example");
  });

  it("marks the settings that are not set", async () => {
    withPermissions();
    const user = userEvent.setup();
    render();

    const table = await screen.findByTestId("integrations-table");
    await waitFor(() => expect(within(table).getByTestId("int-stripe")).toBeInTheDocument());
    await user.click(within(table).getByTestId("int-stripe"));

    const settings = await screen.findByTestId("int-settings");
    expect(within(settings).getByText(/not set/)).toBeInTheDocument();
  });

  it("shows the failure, and frames it by whether anybody expects it to run", async () => {
    withPermissions();
    const user = userEvent.setup();
    render();

    const table = await screen.findByTestId("integrations-table");
    await waitFor(() => expect(within(table).getByTestId("int-github")).toBeInTheDocument());
    await user.click(within(table).getByTestId("int-github"));

    // It is switched on, so the framing is "it is failing" rather than "it was
    // failing when it stopped".
    expect(await screen.findByTestId("int-error")).toHaveTextContent("It is failing");
    expect(screen.getByTestId("int-error")).toHaveTextContent("token expired");
  });

  it("does not offer Save until something has been typed", async () => {
    withPermissions();
    const user = userEvent.setup();
    render();

    const table = await screen.findByTestId("integrations-table");
    await waitFor(() => expect(within(table).getByTestId("int-slack")).toBeInTheDocument());
    await user.click(within(table).getByTestId("int-slack"));

    expect(await screen.findByTestId("save-settings")).toBeDisabled();
  });

  it("saves a setting and says whether anything is still missing", async () => {
    withPermissions();
    const user = userEvent.setup();
    render();

    const table = await screen.findByTestId("integrations-table");
    await waitFor(() => expect(within(table).getByTestId("int-stripe")).toBeInTheDocument());
    await user.click(within(table).getByTestId("int-stripe"));

    await user.type(await screen.findByTestId("setting-secret_ref"), "STRIPE_TOKEN");
    await user.click(screen.getByTestId("save-settings"));

    await waitFor(() =>
      expect(
        (integrationRows.find((item) => item["id"] === "int-stripe")?.["configuration"] as Record<
          string,
          unknown
        >)["secret_ref"],
      ).toBe("STRIPE_TOKEN"),
    );
    expect(await screen.findByText(/has everything it needs/)).toBeInTheDocument();
  });
});

describe("checking the settings", () => {
  it("says it did not contact the provider", async () => {
    // The claim that matters most on this page. A green tick reporting a
    // connection nothing attempted would be the worst lie available here.
    withPermissions();
    const user = userEvent.setup();
    render();

    const table = await screen.findByTestId("integrations-table");
    await waitFor(() => expect(within(table).getByTestId("int-slack")).toBeInTheDocument());
    await user.click(within(table).getByTestId("int-slack"));

    await user.click(await screen.findByTestId("check-settings"));

    const result = await screen.findByTestId("check-result");
    expect(result).toHaveTextContent("Every required setting is present");
    expect(result).toHaveTextContent("does not contact Slack");
  });

  it("is called 'Check settings', not 'Test connection'", async () => {
    withPermissions();
    const user = userEvent.setup();
    render();

    const table = await screen.findByTestId("integrations-table");
    await waitFor(() => expect(within(table).getByTestId("int-slack")).toBeInTheDocument());
    await user.click(within(table).getByTestId("int-slack"));

    // The label is part of the honesty: a button called "Test connection" is a
    // claim before it is even pressed.
    expect(await screen.findByTestId("check-settings")).toHaveTextContent("Check settings");
    expect(screen.queryByText("Test connection")).not.toBeInTheDocument();
  });

  it("names what is missing when the check does not pass", async () => {
    withPermissions();
    const user = userEvent.setup();
    render();

    const table = await screen.findByTestId("integrations-table");
    await waitFor(() => expect(within(table).getByTestId("int-stripe")).toBeInTheDocument());
    await user.click(within(table).getByTestId("int-stripe"));

    await user.click(await screen.findByTestId("check-settings"));

    const result = await screen.findByTestId("check-result");
    expect(result).toHaveTextContent("Something is missing");
    expect(result).toHaveTextContent("secret_ref must be set");
  });
});
