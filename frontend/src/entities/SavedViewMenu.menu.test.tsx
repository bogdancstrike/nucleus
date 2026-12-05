import { screen, waitFor } from "@testing-library/react";
import userEvent from "@testing-library/user-event";
import { http, HttpResponse } from "msw";
import { Route, Routes, useLocation } from "react-router-dom";
import { describe, expect, it } from "vitest";

import type { SavedSearch } from "@/api/explorer";
import { CommandProvider } from "@/commands/CommandContext";
import { EntityHeader } from "@/entities/EntityChrome";
import {
  useEntityView
} from "@/entities/useEntityView";
import TasksBoardPage from "@/pages/entities/TasksBoardPage";
import { savedViews } from "@/test/handlers";
import { renderWithProviders } from "@/test/render";
import { server } from "@/test/server";

/**
 * Saved views on an entity list (§46).
 *
 * The claims:
 *
 * **A view is applied by rewriting the address.** That is what makes it
 * shareable, bookmarkable and indistinguishable from the same question typed
 * by hand — so the test reads the address rather than a component's state.
 *
 * **The reader's own default decides what an empty address shows, and nothing
 * else does.** Not a colleague's default, not one built in the rule builder,
 * and not any address that already says what to show.
 *
 * **A view carrying a rule tree is a link, not an application.** Six facet
 * selects cannot express "overdue OR unassigned", so applying it as filters
 * would show a different set of rows under its name.
 */

const VIEWS = savedViews as unknown as SavedSearch[];

/** The fixture served to the list under test. */
function withViews(items: SavedSearch[] = VIEWS) {
  server.use(
    http.get("/platform/api/saved-searches", () =>
      HttpResponse.json({ items, total: items.length }),
    ),
  );
}

function Address() {
  const location = useLocation();
  return <span data-testid="address">{location.pathname + location.search}</span>;
}

/**
 * A list reduced to the two things this feature touches: the header that
 * carries the menu, and the address the menu writes. Deliberately not one of
 * the six pages — those assert the menu is *there* (it is in `EntityHeader`,
 * so all six have it); this asserts what it does.
 */
function Probe() {
  const view = useEntityView("task", { withInsights: false });
  return <EntityHeader view={view} subtitle="the tasks" />;
}

function render(route = "/tasks", page: React.ReactNode = <Probe />) {
  return renderWithProviders(
    <CommandProvider>
      <Address />
      <Routes>
        <Route path="/tasks" element={page} />
        <Route path="/explore" element={<div>the explorer</div>} />
      </Routes>
    </CommandProvider>,
    { route },
  );
}

async function openMenu() {
  const user = userEvent.setup();
  await user.click(await screen.findByTestId("saved-views"));
  return user;
}

describe("the menu", () => {
  it("opens the list with the reader's default when the address says nothing", async () => {
    withViews();
    render();

    await waitFor(() =>
      expect(screen.getByTestId("address")).toHaveTextContent("f.priority=CRITICAL"),
    );
    expect(screen.getByTestId("address")).toHaveTextContent(`view=${VIEWS[1]!.id}`);
    // And names it, so the reader knows they are not looking at everything.
    expect(await screen.findByTestId("saved-views")).toHaveTextContent("Critical only");
  });

  it("leaves an address that already asks something alone", async () => {
    withViews();
    render("/tasks?f.status=TODO");

    await screen.findByTestId("saved-views");
    await waitFor(() =>
      expect(screen.getByTestId("address")).toHaveTextContent("f.status=TODO"),
    );
    // A link somebody pasted beats a default set weeks ago.
    expect(screen.getByTestId("address")).not.toHaveTextContent("CRITICAL");
  });

  it("applies a chosen view as the whole address, not as a patch", async () => {
    withViews();
    render("/tasks?f.status=TODO&page=3");
    const user = await openMenu();

    await user.click(await screen.findByText("In progress, mine first"));

    await waitFor(() =>
      expect(screen.getByTestId("address")).toHaveTextContent("f.status=IN_PROGRESS"),
    );
    // The page the reader was on belonged to the previous question.
    expect(screen.getByTestId("address")).not.toHaveTextContent("page=3");
  });

  it("offers a rule-builder view where it was built rather than applying it", async () => {
    withViews();
    render();
    await waitFor(() =>
      expect(screen.getByTestId("address")).toHaveTextContent("f.priority=CRITICAL"),
    );
    const user = await openMenu();

    await user.click(await screen.findByText("Overdue or unassigned"));

    expect(await screen.findByText("the explorer")).toBeInTheDocument();
  });

  it("saves the question on screen under a name", async () => {
    const sent: Array<Record<string, unknown>> = [];
    withViews([]);
    server.use(
      http.post("/platform/api/saved-searches", async ({ request }) => {
        const body = (await request.json()) as Record<string, unknown>;
        sent.push(body);
        return HttpResponse.json({ ...VIEWS[0], ...body, id: "saved-1" }, { status: 201 });
      }),
    );
    render("/tasks?f.status=BLOCKED&sort=title&order=asc");
    const user = await openMenu();

    await user.click(await screen.findByText("Save this view…"));
    await user.type(await screen.findByPlaceholderText(/Critical work/), "Blocked work");
    await user.click(screen.getByRole("button", { name: "Save search" }));

    await waitFor(() => expect(sent).toHaveLength(1));
    expect(sent[0]).toMatchObject({
      name: "Blocked work",
      resource_type: "task",
      filters: { status: "BLOCKED" },
      sort: "title",
      order: "asc",
      condition_tree: null,
    });
  });

  it("updates the applied view with what is on screen now", async () => {
    const sent: Array<Record<string, unknown>> = [];
    withViews();
    server.use(
      http.put("/platform/api/saved-searches/:searchId", async ({ request, params }) => {
        const body = (await request.json()) as Record<string, unknown>;
        sent.push({ id: params.searchId, ...body });
        return HttpResponse.json({ ...VIEWS[0], ...body });
      }),
    );
    render(`/tasks?view=${VIEWS[0]!.id}&f.status=DONE&sort=title&order=asc`);
    const user = await openMenu();

    await user.click(await screen.findByText("Update “In progress, mine first”"));

    await waitFor(() => expect(sent).toHaveLength(1));
    expect(sent[0]).toMatchObject({
      id: VIEWS[0]!.id,
      filters: { status: "DONE" },
      sort: "title",
    });
  });

  it("makes the applied view the one this list opens with", async () => {
    const sent: Array<Record<string, unknown>> = [];
    withViews();
    server.use(
      http.put("/platform/api/saved-searches/:searchId", async ({ request }) => {
        const body = (await request.json()) as Record<string, unknown>;
        sent.push(body);
        return HttpResponse.json({ ...VIEWS[0], ...body });
      }),
    );
    render(`/tasks?view=${VIEWS[0]!.id}`);
    const user = await openMenu();

    await user.click(await screen.findByText("Open this list with this view"));

    await waitFor(() => expect(sent).toEqual([{ is_default: true }]));
  });

  it("deletes the applied view after asking, and shows everything again", async () => {
    const deleted: string[] = [];
    withViews();
    server.use(
      http.delete("/platform/api/saved-searches/:searchId", ({ params }) => {
        deleted.push(String(params.searchId));
        return new HttpResponse(null, { status: 204 });
      }),
    );
    render(`/tasks?view=${VIEWS[0]!.id}`);
    const user = await openMenu();

    await user.click(await screen.findByText("Delete “In progress, mine first”…"));
    await user.click(await screen.findByRole("button", { name: "Delete the view" }));

    await waitFor(() => expect(deleted).toEqual([VIEWS[0]!.id]));
    await waitFor(() => expect(screen.getByTestId("address")).not.toHaveTextContent("view="));
  });

  it("offers no editing of somebody else's view", async () => {
    withViews();
    render(`/tasks?view=${VIEWS[3]!.id}`);
    const user = await openMenu();

    // Readable and applicable, and the owner is named — but "Update" belongs
    // to the person who owns it, and the API would refuse it anyway.
    expect(await screen.findByText("Marcus Manager")).toBeInTheDocument();
    expect(screen.queryByText(/^Update /)).not.toBeInTheDocument();
    expect(screen.queryByText("Open this list with this view")).not.toBeInTheDocument();
    expect(screen.queryByText(/^Delete /)).not.toBeInTheDocument();
    await user.click(screen.getByText("Show everything"));
    await waitFor(() => expect(screen.getByTestId("address")).toHaveTextContent("/tasks"));
    expect(screen.getByTestId("address")).not.toHaveTextContent("view=");
  });
});

describe("on a real list", () => {
  it("gives the six entity pages their views by being in the header", async () => {
    withViews();
    render("/tasks", <TasksBoardPage />);

    // The board reads its lanes from the same address the menu writes, so the
    // default arriving means the board is showing the saved question.
    await waitFor(() =>
      expect(screen.getByTestId("address")).toHaveTextContent("f.priority=CRITICAL"),
    );
    expect(await screen.findByTestId("saved-views")).toHaveTextContent("Critical only");
  });
});
