import { fireEvent, screen, waitFor, within } from "@testing-library/react";
import userEvent from "@testing-library/user-event";
import { useLocation } from "react-router-dom";
import { describe, expect, it, vi } from "vitest";

import type { GraphLink, GraphNode } from "@/components/graph/ForceGraph";
import { renderWithProviders } from "@/test/render";

import { GraphWorkbench, type GraphAction } from ".";

const nodes: GraphNode[] = [
  { key: "c1", label: "Acme", size: 10, color: "red", group: "customer", ring: true, labelled: true, openable: true },
  { key: "o1", label: "Order 1", size: 6, color: "blue", group: "order", openable: true },
  { key: "o2", label: "Order 2", size: 6, color: "blue", group: "order" },
  { key: "t1", label: "Ticket 1", size: 6, color: "green", group: "ticket" },
];
const links: GraphLink[] = [
  { source: "c1", target: "o1", label: "placed" },
  { source: "c1", target: "o2", label: "placed" },
  { source: "c1", target: "t1", label: "raised" },
];

function Where() {
  return <output data-testid="where">{useLocation().search}</output>;
}

function setup(extra: { actions?: (key: string) => GraphAction[]; onOpen?: (key: string) => void } = {}) {
  const open = vi.fn();
  const actions = extra.actions ?? ((key: string) => [{ key: "open", label: "Open record", onClick: () => { open(key); } }]);
  const view = renderWithProviders(
    <>
      <GraphWorkbench nodes={nodes} links={links} description="A test graph" actions={actions} onOpen={extra.onOpen} groupLabel={(g) => `${g}s`} />
      <Where />
    </>,
  );
  return { ...view, open };
}

const graph = () => screen.getByRole("group", { name: "A test graph" });
const nodeNamed = (name: string) => within(graph()).queryByRole("button", { name });

describe("the graph workbench", () => {
  it("draws every node, and keeps the chosen view and order in the address", async () => {
    setup();
    expect(nodeNamed("Acme")).toBeInTheDocument();
    expect(screen.getByTestId("graph-order").className).toContain("disabled");
    // A narrow screen (as here) picks the view from a list rather than a segmented row.
    await userEvent.click(screen.getByRole("combobox", { name: "View" }));
    await userEvent.click(await screen.findByTitle("Circle"));
    expect(screen.getByTestId("where").textContent).toContain("gview=circle");
    expect(screen.getByTestId("graph-order").className).not.toContain("disabled");
  });

  it("opens a card on left click, with the neighbours a click away and the page's actions", async () => {
    const { open } = setup();
    fireEvent.click(nodeNamed("Acme")!);
    const card = await screen.findByTestId("graph-node-card");
    expect(within(card).getByText("3 links on the picture")).toBeInTheDocument();
    await userEvent.click(within(card).getByText("Order 1"));
    expect(within(screen.getByTestId("graph-node-card")).getByText("1 link on the picture")).toBeInTheDocument();
    await userEvent.click(within(screen.getByTestId("graph-node-card")).getByRole("button", { name: "Open record" }));
    expect(open).toHaveBeenCalledWith("o1");
    await userEvent.click(within(screen.getByTestId("graph-node-card")).getByRole("button", { name: "Close" }));
    expect(screen.queryByTestId("graph-node-card")).not.toBeInTheDocument();
  });

  it("opens with a double click, through the first action when the page gives no handler", () => {
    const { open } = setup();
    fireEvent.dblClick(nodeNamed("Order 1")!);
    expect(open).toHaveBeenCalledWith("o1");
  });

  it("offers a menu on right click: the page's actions, then hiding — and Reset brings it back", async () => {
    const { open } = setup();
    fireEvent.contextMenu(nodeNamed("Ticket 1")!);
    expect(await screen.findByText("Centre on it")).toBeInTheDocument();
    expect(screen.getByText("Hide every tickets")).toBeInTheDocument();
    await userEvent.click(screen.getByRole("menuitem", { name: "Open record" }));
    expect(open).toHaveBeenCalledWith("t1");

    fireEvent.contextMenu(nodeNamed("Ticket 1")!);
    await userEvent.click(await screen.findByText("Hide it"));
    await waitFor(() => expect(nodeNamed("Ticket 1")).not.toBeInTheDocument());
    expect(screen.getByTestId("graph-show-all")).toHaveTextContent("3 of 4 shown");

    await userEvent.click(screen.getByTestId("graph-reset"));
    await waitFor(() => expect(nodeNamed("Ticket 1")).toBeInTheDocument());
  });

  it("shows one node's neighbourhood on its own, and everything again", async () => {
    setup();
    fireEvent.contextMenu(nodeNamed("Order 1")!);
    await userEvent.click(await screen.findByText("Show only its 1 neighbours"));
    await waitFor(() => expect(nodeNamed("Ticket 1")).not.toBeInTheDocument());
    expect(nodeNamed("Acme")).toBeInTheDocument();
    fireEvent.contextMenu(nodeNamed("Order 1")!);
    await userEvent.click(await screen.findByText("Show everything again"));
    await waitFor(() => expect(nodeNamed("Ticket 1")).toBeInTheDocument());
  });

  it("opens the menu from the keyboard too", async () => {
    setup();
    fireEvent.keyDown(nodeNamed("Acme")!, { key: "F10", shiftKey: true });
    expect(await screen.findByText("Pin here")).toBeInTheDocument();
  });

  it("offers the whole picture's actions on a right click on the background", async () => {
    setup();
    fireEvent.contextMenu(graph());
    expect(await screen.findByText("Fit to screen")).toBeInTheDocument();
    expect(screen.getByText("Nothing is hidden")).toBeInTheDocument();
    await userEvent.click(screen.getByText("Lay out again"));
    await waitFor(() => expect(screen.queryByText("Fit to screen")).not.toBeInTheDocument());
  });

  it("hides and restores a whole group from the legend", async () => {
    setup();
    await userEvent.click(screen.getByRole("button", { name: /orders/ }));
    await waitFor(() => expect(nodeNamed("Order 1")).not.toBeInTheDocument());
    await userEvent.click(screen.getByRole("button", { name: /orders/ }));
    await waitFor(() => expect(nodeNamed("Order 1")).toBeInTheDocument());
  });

  it("keeps the reader's settings for next time, and restores the defaults", async () => {
    setup();
    await userEvent.click(screen.getByTestId("graph-settings"));
    const panel = await screen.findByTestId("graph-settings-panel");
    await userEvent.click(within(panel).getByTestId("graph-setting-arrows"));
    expect(window.localStorage.getItem("nu:1:graph.settings")).toContain('"arrows":true');
    await userEvent.click(within(panel).getByText("None"));
    expect(window.localStorage.getItem("nu:1:graph.settings")).toContain('"labels":"none"');
    await userEvent.click(within(panel).getByTestId("graph-settings-defaults"));
    expect(window.localStorage.getItem("nu:1:graph.settings")).toContain('"arrows":false');
  });

  it("goes full screen and back with Esc", async () => {
    setup();
    await userEvent.click(screen.getByTestId("graph-full"));
    expect(screen.getByTestId("graph-workbench").className).toContain("is-full");
    await userEvent.keyboard("{Escape}");
    expect(screen.getByTestId("graph-workbench").className).not.toContain("is-full");
  });

  it("finds a node by name and picks it", async () => {
    setup();
    await userEvent.click(screen.getByRole("combobox", { name: "Find in graph" }));
    await userEvent.keyboard("Tick");
    await userEvent.click(await screen.findByTitle("Ticket 1"));
    expect(await screen.findByTestId("graph-node-card")).toHaveTextContent("Ticket 1");
  });
});
