import { screen, waitFor } from "@testing-library/react";
import userEvent from "@testing-library/user-event";
import { HttpResponse, delay, http } from "msw";
import { Route, Routes, useLocation } from "react-router-dom";
import { describe, expect, it } from "vitest";

import { CommandProvider, useCommands, usePageCommands } from "@/commands/CommandContext";
import { CommandPalette } from "@/components/CommandPalette";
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
