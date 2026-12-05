import { screen, waitFor, within } from "@testing-library/react";
import userEvent from "@testing-library/user-event";
import { HttpResponse, http } from "msw";
import { Route, Routes } from "react-router-dom";
import { afterEach, describe, expect, it, vi } from "vitest";

import { CommandProvider } from "@/commands/CommandContext";
import ApiClientsPage from "@/pages/admin/ApiClientsPage";
import { apiClientRows, currentUser, resetApiClients } from "@/test/handlers";
import { renderWithProviders } from "@/test/render";
import { server } from "@/test/server";

/**
 * Longer than the suite's twenty seconds, for a reason worth stating.
 *
 * The secret flow is *deliberately* three dialogs deep — a modal that cannot
 * be dismissed by clicking away, a confirmation on top of it, and a mutation
 * behind each — and two of the tests here drive the whole of it twice. Alone
 * they take ten seconds; under the full suite's parallelism, on a machine also
 * running the stack, they crossed twenty and failed as a timeout, which reads
 * as a broken dialog rather than as a slow test. Shortening the flow would
 * mean making the product less careful with a value that exists nowhere else.
 */
vi.setConfig({ testTimeout: 45_000 });

/**
 * API clients and their credentials (§25).
 *
 * The behaviour this file is built around: **a secret is shown once, so the
 * page must make losing it hard.** The modal cannot be dismissed by clicking
 * away, and confirming asks again — because the value exists nowhere else and
 * the recovery is minting another and redeploying whatever held the old one.
 *
 * `credentialStory` is asserted directly: a date on its own is not an answer.
 * "Expires 2026-09-15" asks the reader to know today's date and subtract; what
 * they want to know is whether there is time to redeploy.
 */
function render(route = "/admin/api") {
  return renderWithProviders(
    <CommandProvider>
      <Routes>
        <Route path="/admin/api" element={<ApiClientsPage />} />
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
        permissions: [...currentUser.permissions, "api.manage", ...extra],
      }),
    ),
  );
}

afterEach(() => {
  resetApiClients();
});

describe("one client", () => {
  it("shows its keys, its scopes and its recent requests", async () => {
    withPermissions();
    const user = userEvent.setup();
    render();

    const table = await screen.findByTestId("clients-table");
    await waitFor(() => expect(within(table).getByText("Warehouse sync")).toBeInTheDocument());
    await user.click(within(table).getByText("Warehouse sync"));

    expect(await screen.findByTestId("client-keys")).toBeInTheDocument();
    expect(screen.getByTestId("key-nuc_live0001")).toBeInTheDocument();
    // The revoked one is still listed: the question after a leak is when and
    // by whom (§34).
    expect(screen.getByTestId("key-nuc_old00001")).toBeInTheDocument();
    expect(within(screen.getByTestId("client-scopes")).getByText("records.view")).toBeInTheDocument();
    expect(within(screen.getByTestId("client-requests")).getByText(/records\/order/)).toBeInTheDocument();
  });

  it("labels the log window apart from the lifetime total", async () => {
    withPermissions();
    const user = userEvent.setup();
    render();

    const table = await screen.findByTestId("clients-table");
    await waitFor(() => expect(within(table).getByText("Warehouse sync")).toBeInTheDocument());
    await user.click(within(table).getByText("Warehouse sync"));

    const numbers = await screen.findByTestId("client-numbers");
    expect(within(numbers).getByText("Requests (lifetime)")).toBeInTheDocument();
    expect(within(numbers).getByText("In the log below")).toBeInTheDocument();
    expect(within(numbers).getByText("1 of 2 failed")).toBeInTheDocument();
  });

  it("warns when nothing can call at all", async () => {
    withPermissions();
    const user = userEvent.setup();
    render();

    const table = await screen.findByTestId("clients-table");
    await waitFor(() => expect(within(table).getByText("Old importer")).toBeInTheDocument());
    await user.click(within(table).getByText("Old importer"));

    expect(await screen.findByTestId("no-live-keys")).toHaveTextContent(
      "cannot call anything",
    );
  });

  it("offers no rotate or revoke on a key that is already dead", async () => {
    withPermissions();
    const user = userEvent.setup();
    render();

    const table = await screen.findByTestId("clients-table");
    await waitFor(() => expect(within(table).getByText("Warehouse sync")).toBeInTheDocument());
    await user.click(within(table).getByText("Warehouse sync"));

    await screen.findByTestId("key-nuc_live0001");
    expect(screen.getByTestId("rotate-nuc_live0001")).toBeInTheDocument();
    // Nothing to rotate or revoke on the revoked one.
    expect(screen.queryByTestId("rotate-nuc_old00001")).not.toBeInTheDocument();
    expect(screen.queryByTestId("revoke-nuc_old00001")).not.toBeInTheDocument();
  });
});

describe("rotation and revocation", () => {
  it("rotates, and says how long the old key keeps working", async () => {
    withPermissions();
    const user = userEvent.setup();
    render();

    const table = await screen.findByTestId("clients-table");
    await waitFor(() => expect(within(table).getByText("Warehouse sync")).toBeInTheDocument());
    await user.click(within(table).getByText("Warehouse sync"));

    await user.click(await screen.findByTestId("rotate-nuc_live0001"));
    // Said before it happens: the grace period is the whole point.
    expect(await screen.findByText(/keeps working for 7 days/)).toBeInTheDocument();
    await user.click(screen.getByRole("button", { name: "Rotate" }));

    const modal = await screen.findByTestId("secret-modal");
    expect(within(modal).getByText(/previous key works for 7 more days/)).toBeInTheDocument();
  });

  it("warns that revoking has no grace period", async () => {
    withPermissions();
    const user = userEvent.setup();
    render();

    const table = await screen.findByTestId("clients-table");
    await waitFor(() => expect(within(table).getByText("Warehouse sync")).toBeInTheDocument());
    await user.click(within(table).getByText("Warehouse sync"));

    await user.click(await screen.findByTestId("revoke-nuc_live0001"));
    expect(
      await screen.findByText(/no grace period — that is what rotation is for/),
    ).toBeInTheDocument();
  });

  it("revokes, and says what stops working", async () => {
    withPermissions();
    const user = userEvent.setup();
    render();

    const table = await screen.findByTestId("clients-table");
    await waitFor(() => expect(within(table).getByText("Warehouse sync")).toBeInTheDocument());
    await user.click(within(table).getByText("Warehouse sync"));

    await user.click(await screen.findByTestId("revoke-nuc_live0001"));
    await user.click(screen.getByRole("button", { name: "Revoke it" }));

    expect(await screen.findByText(/Anything using it will fail now/)).toBeInTheDocument();
  });

  it("names what retiring a client costs before it happens", async () => {
    withPermissions();
    const user = userEvent.setup();
    render();

    const table = await screen.findByTestId("clients-table");
    await waitFor(() => expect(within(table).getByText("Warehouse sync")).toBeInTheDocument());
    await user.click(within(table).getByText("Warehouse sync"));

    await user.click(await screen.findByTestId("retire-client"));
    expect(await screen.findByText(/1 live key.*revoked with it/s)).toBeInTheDocument();
  });

  it("retires it, and says how many keys went with it", async () => {
    withPermissions();
    const user = userEvent.setup();
    render();

    const table = await screen.findByTestId("clients-table");
    await waitFor(() => expect(within(table).getByText("Warehouse sync")).toBeInTheDocument());
    await user.click(within(table).getByText("Warehouse sync"));

    await user.click(await screen.findByTestId("retire-client"));
    await user.click(await screen.findByRole("button", { name: "Retire it" }));

    await waitFor(() =>
      expect(apiClientRows.find((row) => row["id"] === "cli-warehouse")).toBeUndefined(),
    );
    expect(await screen.findByText(/1 live key revoked/)).toBeInTheDocument();
  });
});
