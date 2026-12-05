import { screen } from "@testing-library/react";
import userEvent from "@testing-library/user-event";
import { describe, expect, it, vi } from "vitest";

import { TEMPLATES, TEMPLATE_SOURCE } from "@/pages/showcase/docs/sources";
import { STARTERS } from "@/pages/showcase/docs/templateRegistry";
import { renderWithProviders } from "@/test/render";

vi.mock("echarts-for-react", () => ({ default: () => <div data-testid="echart" /> }));

/**
 * Every starter template the gallery lists, drawn on its own.
 *
 * The gallery once listed starters whose files did not exist yet, and each
 * drew as an empty card — so this mounts every registered starter and asks
 * for a real page: a heading, several controls or rows, and enough words that
 * it is not a stub.
 */
function show(id: string) {
  const Page = TEMPLATES[id]?.default;
  if (!Page) throw new Error(`no template file for ${id}`);
  return renderWithProviders(<Page />);
}

describe("every starter template", () => {
  it("has a file for every registered starter, and no file without an entry", () => {
    const ids = STARTERS.map((starter) => starter.id).sort();
    expect(Object.keys(TEMPLATES).sort()).toEqual(ids);
    expect(ids.length).toBeGreaterThanOrEqual(37);
    for (const id of ids) expect(TEMPLATE_SOURCE[id], id).toContain("export default function");
  });

  it.each(STARTERS.map((starter) => starter.id))("%s draws a full page, not an empty card", (id) => {
    const { container } = show(id);
    expect(container.querySelector("h1, h2, h3, .ant-page-header-heading-title, [class*=title]"), id).not.toBeNull();
    expect(container.querySelectorAll("*").length, id).toBeGreaterThanOrEqual(35);
    expect((container.textContent ?? "").replace(/\s+/g, " ").length, id).toBeGreaterThanOrEqual(100);
  });
});

describe("the interactive starters do what they say", () => {
  it("marks every notification read", async () => {
    show("notifications");
    expect(screen.getByText("3 unread")).toBeInTheDocument();
    await userEvent.click(screen.getByRole("button", { name: /Mark all read/ }));
    expect(screen.getByText("All caught up")).toBeInTheDocument();
  });

  it("filters the directory by a skill", async () => {
    show("team-directory");
    await userEvent.type(screen.getByLabelText("Search people"), "French");
    expect(screen.getByText("Lars Holm")).toBeInTheDocument();
    expect(screen.queryByText("Otto Operator")).not.toBeInTheDocument();
  });

  it("stages a permission change and discards it", async () => {
    show("roles-matrix");
    const save = screen.getByRole("button", { name: "Save changes" });
    expect(save).toBeDisabled();
    await userEvent.click(screen.getByLabelText("Viewer: Export records"));
    expect(save).toBeEnabled();
    await userEvent.click(screen.getByRole("button", { name: "Discard" }));
    expect(save).toBeDisabled();
  });

  it("will not leave a step of the multi-step form with a required field empty", async () => {
    show("multi-step-form");
    await userEvent.clear(screen.getByLabelText("Company name"));
    await userEvent.click(screen.getByRole("button", { name: "Next" }));
    expect(await screen.findByText("Name the company")).toBeInTheDocument();
  });

  it("sends a chat message", async () => {
    show("messaging");
    await userEvent.type(screen.getByLabelText("Message"), "On it");
    await userEvent.click(screen.getByRole("button", { name: "Send" }));
    expect(await screen.findByText("On it")).toBeInTheDocument();
  });

  it("answers a help search", async () => {
    show("help-center");
    await userEvent.type(screen.getByLabelText("Search help"), "export");
    expect(screen.getByText(/1 answers for/)).toBeInTheDocument();
  });
});
