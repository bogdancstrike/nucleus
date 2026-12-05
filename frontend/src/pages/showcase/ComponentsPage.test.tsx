import { act, screen, within } from "@testing-library/react";
import userEvent from "@testing-library/user-event";
import { afterEach, describe, expect, it, vi } from "vitest";
import { Route, Routes } from "react-router-dom";

import ComponentsPage, { coverage, inventory } from "@/pages/showcase/ComponentsPage";
import { renderWithProviders } from "@/test/render";

/**
 * The component showcase (§60).
 *
 * The one property that matters is honesty about coverage. A hand-written
 * gallery drifts from the components it documents and is then worse than no
 * gallery, because somebody trusts it — so the inventory is read from the
 * directory and the page publishes what it is *not* showing.
 *
 * So `coverage` is asserted directly: every component in the inventory is
 * either demonstrated or listed as missing, with nothing falling between. And
 * through the page: that the gap is rendered rather than swallowed, and that
 * each demonstration shows the states that are actually decisions.
 */
function render(query = "") {
  return renderWithProviders(
    <Routes>
      <Route path="/showcase/components" element={<ComponentsPage />} />
    </Routes>,
    { route: `/showcase/components${query ? `?q=${encodeURIComponent(query)}` : ""}` },
  );
}

describe("the inventory", () => {
  it("comes from the directory rather than a list typed here", () => {
    const names = inventory();
    // A component added to `src/components` appears the same day; one deleted
    // stops being documented. Neither is true of a hand-kept list.
    expect(names).toContain("StatCard");
    expect(names).toContain("PageHeader");
    expect(names.length).toBeGreaterThan(5);
  });

  it("leaves the tests out, by pattern rather than an ignore list", () => {
    expect(inventory()).not.toContain("ExportButton.test");
    expect(inventory().some((name) => name.includes(".test"))).toBe(false);
  });

  it("is sorted, so the page order is not the filesystem's", () => {
    const names = inventory();
    expect(names).toEqual([...names].sort());
  });

  it("reads a name out of a path", () => {
    expect(
      inventory([
        "../../components/Zebra.tsx",
        "../../components/Alpha.tsx",
        "../../components/Alpha.test.tsx",
      ]),
    ).toEqual(["Alpha", "Zebra"]);
  });
});

describe("what the page admits to", () => {
  it("splits the inventory into shown and missing, with nothing between", () => {
    const found = coverage();
    // The property a drifting gallery loses: every component is accounted
    // for, one way or the other.
    expect(found.shown.length + found.missing.length).toBe(found.total);
    expect(found.total).toBe(inventory().length);
  });

  it("counts a component with no demonstration as missing", () => {
    const found = coverage(["Alpha", "Beta"], ["Alpha"]);
    expect(found.shown).toEqual(["Alpha"]);
    expect(found.missing).toEqual(["Beta"]);
  });

  it("does not count a demonstration of something that no longer exists", () => {
    // A demonstration left behind after the component was deleted would
    // otherwise inflate the coverage — the direction that rots quietly.
    const found = coverage(["Alpha"], ["Alpha", "Removed"]);
    expect(found.total).toBe(1);
    expect(found.shown).toEqual(["Alpha"]);
  });
});

describe("the page", () => {
  it("publishes the gap rather than swallowing it", () => {
    render();
    const gap = screen.getByTestId("coverage-gap");
    const found = coverage();
    if (found.missing.length) {
      // Named, with their files, so the omission is actionable rather than
      // merely admitted.
      expect(gap).toHaveTextContent("no demonstration");
      const table = screen.getByTestId("missing-table");
      for (const name of found.missing) {
        expect(within(table).getByText(name)).toBeInTheDocument();
      }
    } else {
      expect(gap).toHaveTextContent("Every shared component is demonstrated");
    }
  });

  it("shows the number, so coverage is a fact and not an impression", () => {
    render();
    const found = coverage();
    expect(
      screen.getByText(`${found.shown.length} of ${found.total} demonstrated`),
    ).toBeInTheDocument();
  });

  it("demonstrates each component it claims to", () => {
    render();
    for (const name of coverage().shown) {
      expect(screen.getByTestId(`demo-${name}`), name).toBeInTheDocument();
    }
  });

  it("shows the states that are decisions, not one happy path", () => {
    render("polarity");
    const stat = screen.getByTestId("demo-StatCard");
    // The whole point of `polarity`: the same arrow is good news for revenue
    // and bad news for response time.
    expect(within(stat).getByText(/a rise reads as bad news/)).toBeInTheDocument();
    expect(within(stat).getByText(/the same arrow reads as good/)).toBeInTheDocument();

  });

  it("shows both empties", () => {
    render("emptystate");
    const empty = screen.getByTestId("demo-EmptyState");
    expect(within(empty).getByText("No tickets yet")).toBeInTheDocument();
    expect(within(empty).getByText("Nothing matches")).toBeInTheDocument();
  });

  it("shows feature components, and says the shelf is a selection", () => {
    render("nucleus patterns");
    expect(screen.getByTestId("feature-shelf")).toBeInTheDocument();
    expect(screen.getByTestId("demo-widget-card")).toBeInTheDocument();
    expect(screen.getByTestId("demo-kanban-card")).toBeInTheDocument();
    expect(screen.getByTestId("demo-audit-diff")).toBeInTheDocument();
    expect(screen.getByTestId("feature-note")).toHaveTextContent(/selection, not an inventory/);
  });

  it("demonstrates the table's states, and tells the two empties apart", async () => {
    const user = userEvent.setup();
    render("six states");

    const stage = await screen.findByTestId("table-stage");
    expect(within(stage).getByText("Printer on fire")).toBeInTheDocument();

    await user.click(screen.getByText("Nothing yet"));
    const nothing = within(screen.getByTestId("table-stage")).getByTestId("empty-state");
    expect(nothing).toHaveTextContent("No tickets yet");
    // No filters are set, so it must not blame one.
    expect(nothing).not.toHaveTextContent(/filter/i);

    await user.click(screen.getByText("Nothing matched"));
    const matched = within(screen.getByTestId("table-stage")).getByTestId("empty-state");
    expect(matched).toHaveTextContent(/match/i);
    expect(within(matched).getByRole("button", { name: /Clear/ })).toBeInTheDocument();

    await user.click(screen.getByText("Refused"));
    const refused = within(screen.getByTestId("table-stage")).getByTestId("failure-alert");
    expect(refused).toHaveAttribute("data-failure", "forbidden");
    // A refusal names the permission and offers no retry.
    expect(refused).toHaveTextContent("records.view");
    expect(within(refused).queryByRole("button", { name: "Retry" })).not.toBeInTheDocument();
  });
});

describe("the documentation", () => {
  // Three tests rather than one walk: rendering every demo is the expensive
  // part, and clearing the search re-rendered all of them inside one test
  // that then ran past its timeout under load.
  it("indexes every entry by group, and a search keeps its group open", async () => {
    const user = userEvent.setup();
    render("foundations");
    const index = screen.getByRole("complementary", { name: "Components" });
    const foundations = within(index).getByRole("button", { name: /Foundations/ });
    expect(foundations).toHaveAttribute("aria-expanded", "true");
    expect(within(index).getByRole("link", { name: "NxIcon" })).toBeInTheDocument();
    // While a search is narrowing, a fold does not hide the matches.
    await user.click(foundations);
    expect(within(index).queryByRole("link", { name: "NxIcon" })).toBeInTheDocument();
  });

  it("folds every group, and opens them again", async () => {
    const user = userEvent.setup();
    render();
    const index = screen.getByRole("complementary", { name: "Components" });
    await user.click(within(index).getByRole("button", { name: "Collapse all groups" }));
    expect(within(index).queryByRole("link", { name: "PageHeader" })).not.toBeInTheDocument();
    await user.click(within(index).getByRole("button", { name: "Expand all groups" }));
    expect(within(index).getByRole("link", { name: "PageHeader" })).toBeInTheDocument();
    // The whole page — every live demo — renders here, which alone takes
    // seconds; the budget is for that render, not for the interaction.
  }, 45_000);

  it("narrows both the index and the sections as the reader searches", async () => {
    const user = userEvent.setup();
    render();
    const index = screen.getByRole("complementary", { name: "Components" });
    // Pasted rather than typed: every keystroke re-renders every demo.
    await user.click(screen.getByLabelText("Search components"));
    await user.paste("statustag");
    expect(within(index).getByRole("link", { name: "StatusTag" })).toBeInTheDocument();
    expect(within(index).queryByRole("link", { name: "PageHeader" })).not.toBeInTheDocument();
    expect(screen.queryByTestId("demo-PageHeader")).not.toBeInTheDocument();
    expect(screen.getByTestId("demo-StatusTag")).toBeInTheDocument();
    // The whole page — every live demo — renders here, which alone takes
    // seconds; the budget is for that render, not for the interaction.
  }, 45_000);

  it("shows each demo's own source as code, with a copy that says it worked", async () => {
    const user = userEvent.setup();
    const writes: string[] = [];
    Object.defineProperty(navigator, "clipboard", {
      configurable: true,
      value: { writeText: (text: string) => { writes.push(text); return Promise.resolve(); } },
    });
    render("all five tones");
    const demo = screen.getByTestId("demo-file-status-tag.tones");
    await user.click(within(demo).getByText("Code"));
    // The code *is* the demo file: it imports the real component.
    expect(demo).toHaveTextContent('import { StatusTag, type StatusTone } from "@/components/StatusTag";');
    await user.click(within(demo).getByRole("button", { name: /Copy/ }));
    expect(writes[0]).toContain("export default function StatusTagTones");
    expect(await within(demo).findByText("Copied")).toBeInTheDocument();
  });

  it("documents the props of the components it covers", () => {
    render("pageheader");
    const header = screen.getByTestId("demo-PageHeader");
    expect(within(header).getByText("API")).toBeInTheDocument();
    expect(within(header).getByText("onBack")).toBeInTheDocument();
  });
});

describe("the index marks where the reader is", () => {
  afterEach(() => vi.unstubAllGlobals());

  /** An observer the test drives: the band holds the sections it is told. */
  function stubObserver() {
    const callbacks: IntersectionObserverCallback[] = [];
    vi.stubGlobal(
      "IntersectionObserver",
      class {
        constructor(callback: IntersectionObserverCallback) {
          callbacks.push(callback);
        }
        observe() {}
        disconnect() {}
      },
    );
    return (entries: Array<{ id: string; top: number; on: boolean }>) =>
      act(() => {
        const records = entries.map(({ id, top, on }) => {
          const target = document.getElementById(`doc-${id}`)!;
          target.getBoundingClientRect = () => new DOMRect(0, top, 10, 10);
          return { target, isIntersecting: on } as unknown as IntersectionObserverEntry;
        });
        callbacks.at(-1)!(records, {} as IntersectionObserver);
      });
  }

  it("keeps the entry that was clicked while the page scrolls to it, and follows the reader's own scrolling after", async () => {
    const band = stubObserver();
    window.HTMLElement.prototype.scrollIntoView = () => undefined;
    render();
    const nav = screen.getByRole("navigation");
    await userEvent.click(within(nav).getByRole("link", { name: "PageHeader" }));
    expect(within(nav).getByRole("link", { name: "PageHeader" })).toHaveAttribute("aria-current", "location");

    // The smooth scroll passes another section on its way.
    band([{ id: "colours", top: 200, on: true }]);
    expect(within(nav).getByRole("link", { name: "PageHeader" })).toHaveAttribute("aria-current", "location");

    // The reader scrolls: the topmost section in the band is marked, whatever order the records came in.
    window.dispatchEvent(new Event("wheel"));
    band([
      { id: "colours", top: -400, on: false },
      { id: "card", top: 300, on: true },
      { id: "glass", top: 180, on: true },
    ]);
    expect(within(nav).getByRole("link", { name: "Glass panel" })).toHaveAttribute("aria-current", "location");
    band([{ id: "glass", top: 0, on: false }]);
    expect(within(nav).getByRole("link", { name: "Card" })).toHaveAttribute("aria-current", "location");
  });
});
