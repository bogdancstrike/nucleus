import { fireEvent, screen, waitFor, within } from "@testing-library/react";
import userEvent from "@testing-library/user-event";
import { http, HttpResponse } from "msw";
import { describe, expect, it, vi } from "vitest";

import { NetworkView } from "@/components/relationships/NetworkView";
import { renderWithProviders } from "@/test/render";
import { server } from "@/test/server";

const extra = (key: string, label: string) => ({
  key, id: key.split(":")[1], label, summary: "", entity: key.split(":")[0], entity_label: "Projects",
  explorable: true, status: "ACTIVE", anchor: false, community: "", degree: 1, updated_at: null,
});

async function drawn() {
  renderWithProviders(<NetworkView focus="customer" onFocus={vi.fn()} onExplore={vi.fn()} />);
  return screen.findByTestId("force-graph");
}
const node = (graph: HTMLElement, name: RegExp) => within(graph).getByRole("button", { name });

describe("the community graph's own menu", () => {
  it("brings a record's neighbours in from the data", async () => {
    server.use(
      http.get("/platform/api/relationships/expand", ({ request }) => {
        expect(new URL(request.url).searchParams.get("key")).toBe("order:o1");
        return HttpResponse.json({
          nodes: [extra("project:p9", "Atlas rollout")],
          edges: [{ source: "order:o1", target: "project:p9", relation: "project_id", label: "Project", bridge: false }],
          has_more: true, total: 12,
        });
      }),
    );
    const graph = await drawn();
    fireEvent.contextMenu(node(graph, /^ORD-00001/));
    await userEvent.click(await screen.findByRole("menuitem", { name: /Bring in its neighbours/ }));
    expect(await within(graph).findByRole("button", { name: /^Atlas rollout/ })).toBeInTheDocument();
    expect(await screen.findByText("1 more record added (12 in all)")).toBeInTheDocument();
  });

  it("finds the path between two records and spotlights it, until cleared", async () => {
    server.use(
      http.get("/platform/api/relationships/path", () =>
        HttpResponse.json({
          found: true, depth: 2,
          nodes: [{ ...extra("order:o1", "ORD-00001") }, extra("customer:c1", "Northwind Partners"), extra("ticket:t1", "TIC-00001")],
          edges: [],
        }),
      ),
    );
    const graph = await drawn();
    fireEvent.contextMenu(node(graph, /^ORD-00001/));
    await userEvent.click(await screen.findByRole("menuitem", { name: /Find a path from here…/ }));
    expect(screen.getByText("Right-click a second record for the path")).toBeInTheDocument();
    fireEvent.contextMenu(node(graph, /^TIC-00001/));
    await userEvent.click(await screen.findByRole("menuitem", { name: /Path from ORD-00001 to here/ }));
    expect(await screen.findByText("Joined in 2 steps")).toBeInTheDocument();
    await waitFor(() => expect(node(graph, /^Stonebridge Group/).getAttribute("class")).toContain("nu-dimmed"));
    expect(node(graph, /^Northwind Partners/).getAttribute("class")).not.toContain("nu-dimmed");
    await userEvent.click(screen.getByRole("button", { name: "Clear the path" }));
    await waitFor(() => expect(node(graph, /^Stonebridge Group/).getAttribute("class")).not.toContain("nu-dimmed"));
  });

  it("says so when no path joins the two, or the server fails", async () => {
    server.use(
      http.get("/platform/api/relationships/path", () => HttpResponse.json({ found: false, depth: 0, nodes: [], edges: [] })),
      http.get("/platform/api/relationships/expand", () => HttpResponse.json({ detail: "no" }, { status: 500 })),
    );
    const graph = await drawn();
    fireEvent.contextMenu(node(graph, /^ORD-00001/));
    await userEvent.click(await screen.findByRole("menuitem", { name: /Find a path from here…/ }));
    fireEvent.contextMenu(node(graph, /^TIC-00001/));
    await userEvent.click(await screen.findByRole("menuitem", { name: /Path from ORD-00001 to here/ }));
    expect(await screen.findByText("No chain of links joins these two within four steps")).toBeInTheDocument();
    fireEvent.contextMenu(node(graph, /^TIC-00001/));
    await userEvent.click(await screen.findByRole("menuitem", { name: /Bring in its neighbours/ }));
    expect(await screen.findByText("Its neighbours could not be loaded")).toBeInTheDocument();
  });
});
