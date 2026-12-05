import { screen, waitFor } from "@testing-library/react";
import userEvent from "@testing-library/user-event";
import { HttpResponse, delay, http } from "msw";
import { describe, expect, it } from "vitest";
import { Route, Routes, useLocation } from "react-router-dom";

import { CommandPalette, recordAddress } from "@/components/CommandPalette";
import { firstValue, rankEntries, type PaletteEntry } from "@/components/CommandPalette/palette";
import { CommandProvider, useCommands, usePageCommands } from "@/commands/CommandContext";
import { globalHits } from "@/test/handlers";
import { renderWithProviders } from "@/test/render";
import { server } from "@/test/server";

/**
 * The palette reaches records, not only pages (§31, §32).
 *
 * Its own docstring said records were "later" for the life of the project,
 * which made the palette a navigation menu with a fuzzy match — and the thing
 * somebody actually wants from `Ctrl-K` is "TSK-00042, enter, be there".
 *
 * Two claims are worth the reader's attention:
 *
 * **A record goes to its own page when there is one.** `/files` and
 * `/admin/users` list records the router serves no `:id` route for, so those
 * open in the explorer narrowed to the record — sending somebody to a 404
 * would be worse than a filtered list.
 *
 * **The server's matches are not filtered again.** `cmdk` fuzzy-matches every
 * item against the same term the server already matched on, and its match on
 * a label like "REC-00031" hides a row that matched on a description.
 */

function Address() {
  const location = useLocation();
  return <span data-testid="address">{location.pathname + location.search}</span>;
}

function Page() {
  const { setOpen } = useCommands();
  usePageCommands("probe", [
    { id: "probe.act", label: "Do the page's thing", run: () => setOpen(false) },
  ]);
  return <button onClick={() => setOpen(true)}>open the palette</button>;
}

function render(route = "/tasks") {
  return renderWithProviders(
    <CommandProvider>
      <Address />
      <CommandPalette />
      <Routes>
        <Route path="/tasks" element={<Page />} />
        <Route path="/tasks/:id" element={<div>the task page</div>} />
        <Route path="/explore" element={<div>the explorer</div>} />
        <Route path="/orders" element={<div>the ledger</div>} />
      </Routes>
    </CommandProvider>,
    { route },
  );
}

/** Render the page, then open the palette from it, as a reader does. */
async function openPalette(route = "/tasks") {
  const user = userEvent.setup();
  render(route);
  await user.click(await screen.findByText("open the palette"));
  await screen.findByPlaceholderText(/Search pages, records and actions/);
  return user;
}

describe("the palette", () => {
  it("offers the current page's own actions first", async () => {
    await openPalette();
    // "On this page" is the group a page contributes, and the heading names
    // where the reader is rather than saying "Page".
    expect(await screen.findByText("Do the page's thing")).toBeInTheDocument();
  });

  it("navigates to a destination", async () => {
    const user = await openPalette();
    await user.type(screen.getByPlaceholderText(/Search pages/), "orders");
    await user.click(await screen.findByText("Orders"));

    expect(await screen.findByText("the ledger")).toBeInTheDocument();
  });

  it("puts the best match first, so Enter opens the page named rather than a page action that merely fuzzy-matches", async () => {
    // cmdk re-sorts groups by looking up `[data-value="<encoded id>"]`, and a
    // group's id is its heading unless it is given one: a heading with a space
    // ("On Tasks", "Quick views") never matched, so that group stayed on top
    // and Enter ran its weak match — "tickets" on the dashboard opened
    // Analytics.
    function Fuzzy() {
      const { setOpen } = useCommands();
      usePageCommands("fuzzy", [
        { id: "fuzzy.act", label: "Overview", keywords: "rendered desk", run: () => setOpen(false) },
      ]);
      return <button onClick={() => setOpen(true)}>open the palette</button>;
    }
    const user = userEvent.setup();
    renderWithProviders(
      <CommandProvider>
        <CommandPalette />
        <Routes>
          <Route path="/tasks" element={<Fuzzy />} />
          <Route path="/orders" element={<div>the ledger</div>} />
        </Routes>
      </CommandProvider>,
      { route: "/tasks" },
    );
    await user.click(await screen.findByText("open the palette"));
    await user.type(await screen.findByPlaceholderText(/Search pages/), "orders");
    await waitFor(() =>
      expect(document.querySelector('[cmdk-item][data-selected="true"]')).toHaveTextContent("Orders"),
    );
    await user.keyboard("{Enter}");
    expect(await screen.findByText("the ledger")).toBeInTheDocument();
  });

  it("finds records once two letters are typed, and opens the record's page", async () => {
    server.use(
      http.get("/platform/api/search/global", () => HttpResponse.json(globalHits)),
    );
    const user = await openPalette();

    await user.type(screen.getByPlaceholderText(/Search pages/), "migration");

    const hit = await screen.findByText("TSK-00042");
    // The dataset and the field that matched, beside the label: a ranked list
    // drawn from six tables is unreadable without them.
    expect(screen.getByText(/Tasks · Title/)).toBeInTheDocument();
    await user.click(hit);

    expect(await screen.findByText("the task page")).toBeInTheDocument();
    expect(screen.getByTestId("address")).toHaveTextContent("/tasks/task-1");
  });

  it("sends a record whose dataset has no page to the explorer", async () => {
    server.use(
      http.get("/platform/api/search/global", () => HttpResponse.json(globalHits)),
    );
    const user = await openPalette();
    await user.type(screen.getByPlaceholderText(/Search pages/), "migration");

    await user.click(await screen.findByText("migration-plan.pdf"));

    await waitFor(() =>
      expect(screen.getByTestId("address")).toHaveTextContent(
        "/explore?resource=file&f.id=file-1",
      ),
    );
  });

  it("asks the server nothing for a single letter", async () => {
    const asked: string[] = [];
    server.use(
      http.get("/platform/api/search/global", ({ request }) => {
        asked.push(new URL(request.url).searchParams.get("q") ?? "");
        return HttpResponse.json(globalHits);
      }),
    );
    const user = await openPalette();
    const box = screen.getByPlaceholderText(/Search pages/);

    await user.type(box, "m");
    await user.type(box, "igration");

    // Asserted by what *was* asked rather than by waiting to see nothing: the
    // single letter never reaches the server, because one letter matches most
    // of a database and the answer would be discarded by the next keystroke.
    await waitFor(() => expect(asked.length).toBeGreaterThan(0));
    expect(asked).not.toContain("m");
    expect(asked[asked.length - 1]).toBe("migration");
  });

  it("forgets the last search when it reopens", async () => {
    const user = await openPalette();
    await user.type(screen.getByPlaceholderText(/Search pages/), "orders");
    await user.keyboard("{Escape}");

    await user.click(screen.getByText("open the palette"));

    // A palette that reopens showing the last search answers the previous
    // question.
    expect(await screen.findByPlaceholderText(/Search pages/)).toHaveValue("");
  });
});

describe("where a record opens", () => {
  it("is its own page for a dataset the router serves one for", () => {
    expect(
      recordAddress(
        { resource_type: "order", id: "order-9" } as never,
        "/orders",
      ),
    ).toBe("/orders/order-9");
  });

  it("is the explorer, narrowed, for one it does not", () => {
    expect(
      recordAddress({ resource_type: "file", id: "file-9" } as never, "/files"),
    ).toBe("/explore?resource=file&f.id=file-9");
  });
});

describe("ranking the rows", () => {
  const entry = (group: PaletteEntry["group"], value: string): PaletteEntry<null> => ({ group, value, extra: null });
  const entries = [
    entry("page", "page:a:Overview rendered desk"),
    entry("general", "nav:/orders:Records Orders"),
    entry("general", "nav:/tickets:Work Tickets"),
    entry("records", "record:order:1:ORD-1 orders backlog"),
    entry("settings", "setting:theme:Switch to the dark theme"),
  ];
  const score = (value: string, search: string) => (value.toLowerCase().includes(search) ? (value.startsWith("nav") ? 2 : 1) : 0);

  it("keeps every group in its place while nothing is typed, with no best match", () => {
    const ranked = rankEntries(entries, "  ", score);
    expect(ranked.best).toBeNull();
    expect(ranked.groups.map((g) => g.key)).toEqual(["page", "general", "records", "views", "settings"]);
    expect(firstValue(ranked)).toBe("page:a:Overview rendered desk");
  });

  it("draws the best match once, on top, and never re-orders the groups", () => {
    const ranked = rankEntries(entries, "orders", score);
    expect(ranked.best?.value).toBe("nav:/orders:Records Orders");
    expect(ranked.groups.map((g) => g.key)).toEqual(["page", "general", "records", "views", "settings"]);
    // Not listed again under its group.
    expect(ranked.groups.find((g) => g.key === "general")!.entries).toEqual([]);
    expect(ranked.groups.find((g) => g.key === "records")!.entries.map((e) => e.value)).toEqual(["record:order:1:ORD-1 orders backlog"]);
  });

  it("lets a record be the best match only when nothing local matches", () => {
    expect(rankEntries(entries, "backlog", score).best?.value).toBe("record:order:1:ORD-1 orders backlog");
    expect(rankEntries(entries, "orders", score).best?.group).toBe("general");
  });

  it("lists a row once, however many times it is offered", () => {
    const ranked = rankEntries([...entries, entry("general", "nav:/tickets:Work Tickets")], "", score);
    expect(ranked.groups.find((g) => g.key === "general")!.entries).toHaveLength(2);
  });

  it("has nothing to highlight when nothing matches", () => {
    const ranked = rankEntries(entries, "zzz", score);
    expect(ranked.best).toBeNull();
    expect(firstValue(ranked)).toBe("");
  });
});

describe("the palette, as it behaves", () => {
  it("shows no records from an earlier term under a later one, and says it is searching meanwhile", async () => {
    server.use(
      http.get("/platform/api/search/global", async ({ request }) => {
        const q = new URL(request.url).searchParams.get("q") ?? "";
        if (q === "migration") await delay(400);
        return HttpResponse.json({ ...globalHits, query: q });
      }),
    );
    const user = await openPalette();
    const box = screen.getByPlaceholderText(/Search pages/);
    await user.type(box, "mi");
    expect(await screen.findByText("TSK-00042")).toBeInTheDocument();

    await user.type(box, "gration");
    // The "mi" answer is gone the moment the term changes; the palette says
    // it is asking instead.
    expect(await screen.findByText(/Searching records/)).toBeInTheDocument();
    expect(screen.queryByText("TSK-00042")).not.toBeInTheDocument();
    expect(await screen.findByText("TSK-00042", {}, { timeout: 2000 })).toBeInTheDocument();
    expect(screen.queryByText(/Searching records/)).not.toBeInTheDocument();
  });

  it("abandons the request for a term already typed past", async () => {
    const aborted: string[] = [];
    server.use(
      http.get("/platform/api/search/global", async ({ request }) => {
        const q = new URL(request.url).searchParams.get("q") ?? "";
        request.signal.addEventListener("abort", () => aborted.push(q));
        await delay(q === "mig" ? 800 : 10);
        return HttpResponse.json({ ...globalHits, query: q });
      }),
    );
    const user = await openPalette();
    const box = screen.getByPlaceholderText(/Search pages/);
    await user.type(box, "mig");
    await new Promise((resolve) => setTimeout(resolve, 300));
    await user.type(box, "ration");
    await waitFor(() => expect(aborted).toContain("mig"));
  });

  it("keeps the highlight where the arrow keys put it when records arrive", async () => {
    server.use(
      http.get("/platform/api/search/global", async () => {
        await delay(300);
        return HttpResponse.json(globalHits);
      }),
    );
    const user = await openPalette();
    await user.type(screen.getByPlaceholderText(/Search pages/), "ta");
    const before = document.querySelector('[cmdk-item][data-selected="true"]')?.textContent;
    await user.keyboard("{ArrowDown}");
    const chosen = document.querySelector('[cmdk-item][data-selected="true"]')?.textContent;
    expect(chosen).not.toBe(before);
    await screen.findByText("TSK-00042", {}, { timeout: 2000 });
    expect(document.querySelector('[cmdk-item][data-selected="true"]')?.textContent).toBe(chosen);
  });

  it("wraps the arrow keys from the last row to the first, across groups", async () => {
    const user = await openPalette();
    const first = document.querySelector('[cmdk-item][data-selected="true"]')?.textContent;
    await user.keyboard("{ArrowUp}");
    const last = [...document.querySelectorAll("[cmdk-item]")].pop()?.textContent;
    expect(document.querySelector('[cmdk-item][data-selected="true"]')?.textContent).toBe(last);
    await user.keyboard("{ArrowDown}");
    expect(document.querySelector('[cmdk-item][data-selected="true"]')?.textContent).toBe(first);
  });

  it("says plainly when nothing matches", async () => {
    const user = await openPalette();
    await user.type(screen.getByPlaceholderText(/Search pages/), "x");
    await user.type(screen.getByPlaceholderText(/Search pages/), "qzv");
    expect(await screen.findByText(/Nothing matches “xqzv”/)).toBeInTheDocument();
  });

  it("gives focus back to what had it when it closes", async () => {
    const user = await openPalette();
    await user.keyboard("{Escape}");
    await waitFor(() => expect(screen.getByText("open the palette")).toHaveFocus());
  });
});
