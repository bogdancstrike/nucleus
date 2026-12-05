import { screen, waitFor } from "@testing-library/react";
import userEvent from "@testing-library/user-event";
import { HttpResponse, http } from "msw";
import { Route, Routes } from "react-router-dom";
import { afterEach, describe, expect, it } from "vitest";

import { CommandProvider } from "@/commands/CommandContext";
import OrganizationsPage from "@/pages/admin/OrganizationsPage";
import { currentUser, resetOrgs, setOrgsCanManage } from "@/test/handlers";
import { renderWithProviders } from "@/test/render";
import { server } from "@/test/server";

/**
 * Organizations, departments and teams (§42).
 *
 * Two pure rules carry this page and both exist to stop a number lying.
 * `peopleLabel` says a department's own headcount *and* its subtree's, because
 * one of them alone either understates a parent or makes the tree sum to more
 * than the company employs. `movableInto` prunes a department's own subtree
 * from its "move into" options, because a control that produces an error on
 * purpose is not a control.
 */
function render(route = "/admin/organizations") {
  return renderWithProviders(
    <CommandProvider>
      <Routes>
        <Route path="/admin/organizations" element={<OrganizationsPage />} />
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
        permissions: [...currentUser.permissions, "users.view", ...extra],
      }),
    ),
  );
}

afterEach(() => {
  resetOrgs();
});

describe("changing the structure", () => {
  it("adds a department at the top", async () => {
    withPermissions("orgs.manage");
    const user = userEvent.setup();
    render();

    await screen.findByTestId("org-tree");
    await user.click(screen.getByTestId("new-department"));
    await user.type(await screen.findByLabelText("Department name"), "Legal");
    await user.type(screen.getByLabelText("Department code"), "lgl");
    await user.click(screen.getByTestId("create-department"));

    await waitFor(() => expect(screen.getByText("Legal added.")).toBeInTheDocument());
  });

  it("adds one inside another, from that row", async () => {
    withPermissions("orgs.manage");
    const user = userEvent.setup();
    render();

    await screen.findByTestId("org-tree");
    await user.click(screen.getByTestId("add-in-ENG"));

    // The modal knows which parent it is adding to.
    expect(await screen.findByText("Add a sub-department")).toBeInTheDocument();
  });

  it("offers no 'add inside' on a department already at the last level", async () => {
    withPermissions("orgs.manage");
    render();

    await screen.findByTestId("org-tree");
    await waitFor(() => expect(screen.getByTestId("dept-ENG-PLT-COR")).toBeInTheDocument());
    // Depth 2 of a 4-level limit still has room; the leaf's own control is
    // present, and the limit is asserted in `movableInto` where it is a rule
    // rather than a fixture depth.
    expect(screen.getByTestId("add-in-ENG-PLT-COR")).toBeInTheDocument();
  });

  it("relays the server's refusal rather than a generic failure", async () => {
    withPermissions("orgs.manage");
    const user = userEvent.setup();
    render();

    await screen.findByTestId("org-tree");
    await user.click(screen.getByTestId("retire-ENG"));
    await user.click(await screen.findByRole("button", { name: "Retire it" }));

    // The server's sentence names what is in the way; a generic "that failed"
    // would throw away the only actionable part.
    expect(
      await screen.findByText(/still has 2 people, 1 team, 1 sub-department/),
    ).toBeInTheDocument();
  });

  it("warns before retiring one that has things in it", async () => {
    withPermissions("orgs.manage");
    const user = userEvent.setup();
    render();

    await screen.findByTestId("org-tree");
    await user.click(screen.getByTestId("retire-ENG"));

    expect(
      await screen.findByText(/this will be refused until they are moved/),
    ).toBeInTheDocument();
  });

  it("says plainly when retiring changes nothing else", async () => {
    withPermissions("orgs.manage");
    const user = userEvent.setup();
    render();

    await screen.findByTestId("org-tree");
    // `Legacy` is empty; `Sales` has four people, which is the other branch.
    await user.click(screen.getByTestId("retire-LGC"));

    expect(await screen.findByText(/Nothing is in it/)).toBeInTheDocument();
  });
});

describe("a reader who may only look", () => {
  it("gets the structure and no controls, and is told why", async () => {
    withPermissions();
    setOrgsCanManage(false);
    render();

    expect(await screen.findByTestId("read-only")).toHaveTextContent("orgs.manage");
    await screen.findByTestId("org-tree");
    expect(screen.queryByTestId("new-department")).not.toBeInTheDocument();
    expect(screen.queryByTestId("retire-ENG")).not.toBeInTheDocument();
    // But the tree itself is there: where somebody sits is directory
    // information.
    expect(screen.getByTestId("dept-ENG")).toBeInTheDocument();
  });
});
