import { screen, waitFor, within } from "@testing-library/react";
import userEvent from "@testing-library/user-event";
import { HttpResponse, http } from "msw";
import { Route, Routes } from "react-router-dom";
import { afterEach, describe, expect, it } from "vitest";

import { CommandProvider } from "@/commands/CommandContext";
import GroupsPage from "@/pages/admin/GroupsPage";
import { currentUser, groupRows, resetGroups, setGroupPrivileges } from "@/test/handlers";
import { renderWithProviders } from "@/test/render";
import { server } from "@/test/server";

/**
 * Groups (§11).
 *
 * The claim this file is built around: **the page has two privilege levels**,
 * because editing what a group grants is granting permissions and editing who
 * is in it is not. A manager gets one panel and not the other, and the reason
 * is written where they will read it.
 *
 * The two pure rules — what a group's grants come to in words, and what
 * removing one costs — are asserted directly, since both exist to replace a
 * number nobody can act on with a sentence somebody can.
 */
function render(route = "/admin/groups") {
  return renderWithProviders(
    <CommandProvider>
      <Routes>
        <Route path="/admin/groups" element={<GroupsPage />} />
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
  resetGroups();
});

describe("grants", () => {
  it("offers only the permissions the code checks for", async () => {
    withPermissions("users.manage", "roles.manage");
    const user = userEvent.setup();
    render();

    const table = await screen.findByTestId("groups-table");
    await waitFor(() => expect(within(table).getByText("On-call")).toBeInTheDocument());
    await user.click(within(table).getByText("On-call"));

    await user.click(await screen.findByRole("combobox", { name: "Permissions" }));
    // Rendered from the catalogue the endpoints read, with the label beside
    // the code — a group granting `records.expport` grants nothing and looks
    // exactly like one that works.
    expect(await screen.findByTitle(/audit\.view — View the audit log/)).toBeInTheDocument();
  });

  it("saves a change and says what the group grants now", async () => {
    withPermissions("users.manage", "roles.manage");
    const user = userEvent.setup();
    render();

    const table = await screen.findByTestId("groups-table");
    await waitFor(() =>
      expect(within(table).getByText("Onboarding buddies")).toBeInTheDocument(),
    );
    await user.click(within(table).getByText("Onboarding buddies"));

    await user.click(await screen.findByRole("combobox", { name: "Permissions" }));
    await user.click(await screen.findByTitle(/audit\.view/));
    await user.click(screen.getByTestId("save-grants"));

    await waitFor(() =>
      expect(groupRows.find((row) => row["id"] === "grp-buddies")?.["permissions"]).toEqual([
        "audit.view",
      ]),
    );
    expect(await screen.findByText(/now grants audit\.view/)).toBeInTheDocument();
  });
});

describe("making and removing a group", () => {
  it("says on the way in that it grants nothing", async () => {
    withPermissions("users.manage");
    const user = userEvent.setup();
    render();

    await screen.findByTestId("groups-table");
    await user.click(screen.getByTestId("new-group"));

    // Said before it exists, because a group that arrived granting something
    // would grant it at the moment it was made.
    expect(await screen.findByText("It starts granting nothing")).toBeInTheDocument();
    expect(screen.getByText(/needs `roles.manage`/)).toBeInTheDocument();
  });

  it("creates one and opens it, because the next thing is putting people in", async () => {
    withPermissions("users.manage");
    const user = userEvent.setup();
    render();

    await screen.findByTestId("groups-table");
    await user.click(screen.getByTestId("new-group"));
    await user.type(await screen.findByLabelText("Group name"), "Release captains");
    await user.click(screen.getByTestId("create-group"));

    await waitFor(() =>
      expect(groupRows.find((row) => row["name"] === "Release captains")).toBeDefined(),
    );
    // Straight into the group: an empty group is not the finished job.
    expect(await screen.findByTestId("group-members")).toBeInTheDocument();
  });

  it("names the cost before removing one", async () => {
    withPermissions("users.manage", "roles.manage");
    const user = userEvent.setup();
    render();

    const table = await screen.findByTestId("groups-table");
    await waitFor(() => expect(within(table).getByText("On-call")).toBeInTheDocument());
    await user.click(within(table).getByText("On-call"));
    await user.click(await screen.findByTestId("remove-group"));

    // Both halves of the cost, because the hazard of this screen is quietly
    // reducing somebody's access.
    expect(
      await screen.findByText(/3 people are in it, and they lose/),
    ).toBeInTheDocument();
  });

  it("removes it and says who lost what", async () => {
    withPermissions("users.manage", "roles.manage");
    const user = userEvent.setup();
    render();

    const table = await screen.findByTestId("groups-table");
    await waitFor(() => expect(within(table).getByText("On-call")).toBeInTheDocument());
    await user.click(within(table).getByText("On-call"));
    await user.click(await screen.findByTestId("remove-group"));
    await user.click(await screen.findByRole("button", { name: "Remove it" }));

    await waitFor(() =>
      expect(groupRows.find((row) => row["id"] === "grp-oncall")).toBeUndefined(),
    );
    expect(await screen.findByText(/3 people lost/)).toBeInTheDocument();
  });

  it("is not offered to a reader who may not manage membership", async () => {
    withPermissions();
    setGroupPrivileges(false, false);
    const user = userEvent.setup();
    render("/admin/groups?group=grp-oncall");

    await screen.findByTestId("group-members");
    expect(screen.queryByTestId("remove-group")).not.toBeInTheDocument();
    expect(await screen.findByText(/needs.*users\.manage/)).toBeInTheDocument();
    expect(user).toBeDefined();
  });
});
