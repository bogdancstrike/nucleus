import { screen, within } from "@testing-library/react";
import userEvent from "@testing-library/user-event";
import { HttpResponse, http } from "msw";
import { Route, Routes } from "react-router-dom";
import { describe, expect, it } from "vitest";

import { CommandProvider } from "@/commands/CommandContext";
import OrdersLedgerPage from "@/pages/entities/OrdersLedgerPage";
import { currentUser, explorerCatalogue } from "@/test/handlers";
import { renderWithProviders } from "@/test/render";
import { server } from "@/test/server";

/**
 * Bulk selection, through the page that carries it (§43, §75).
 *
 * Tested on the ledger rather than on the hook in isolation, because the claims
 * worth making are about what a reader can do: tick rows, be told what would
 * happen *before* it happens, and read both halves of what did.
 *
 * The three properties:
 *
 * **The preview is not skippable.** The dialog asks the server what the
 * selection covers and renders the split — ticked by hand against matched by
 * filter — because those two are trusted differently and one total hides which
 * of them somebody is about to act on.
 *
 * **A partial result is shown in full.** The fixture always refuses one row of
 * a multi-row gesture, so the panel that reports "n applied, 1 refused" cannot
 * ship untested.
 *
 * **A refusal is on the button.** A reader who cannot delete gets a disabled
 * control naming the permission, not a dialog that takes their confirmation
 * first (§76).
 */

function render() {
  return renderWithProviders(
    <CommandProvider>
      <Routes>
        <Route path="/orders" element={<OrdersLedgerPage />} />
        <Route path="/orders/:id" element={<div>the order</div>} />
      </Routes>
    </CommandProvider>,
    { route: "/orders" },
  );
}

/**
 * Tick the first `count` data rows, the way a reader does.
 *
 * Waits for a *row* rather than for the table: the table renders as soon as
 * the columns are known, so `findByRole("table")` resolves while the only
 * checkbox on screen is the header's — which selects the nothing that is
 * loaded, and every later assertion is then measured against a selection that
 * was never made. The first version of this helper did exactly that.
 */
async function tick(user: ReturnType<typeof userEvent.setup>, count: number) {
  await screen.findAllByText(/ORD-/);
  const table = screen.getByRole("table");
  const boxes = within(table).getAllByRole("checkbox");
  expect(boxes.length).toBeGreaterThan(count);
  // The first is the header's "select the page"; the rest are rows.
  for (let index = 1; index <= count; index += 1) {
    await user.click(boxes[index]!);
  }
}

describe("an approval rule on the change", () => {
  it("reports held rows as pending approval, not as applied", async () => {
    server.use(
      http.post("/platform/api/records/:resourceType/bulk", () =>
        HttpResponse.json({
          resource_type: "order",
          action: "update",
          requested: 2,
          applied: 0,
          unchanged: 0,
          failed: [],
          held: [
            { id: "o1", title: "ORD-1" },
            { id: "o2", title: "ORD-2" },
          ],
          records: [],
          message: "Updated 0 orders.",
        }),
      ),
    );
    const user = userEvent.setup();
    render();
    await tick(user, 2);

    await user.click(screen.getByTestId("bulk-delete"));
    await screen.findByTestId("bulk-preview");
    await user.click(screen.getByTestId("bulk-confirm"));

    const held = await screen.findByTestId("bulk-held");
    expect(held).toHaveTextContent("2 records are pending approval");
    expect(held).toHaveTextContent("ORD-1, ORD-2");
  });
});

describe("a role without records.bulk", () => {
  it("is refused both gestures on the control", async () => {
    server.use(
      http.get("/platform/api/me", () =>
        HttpResponse.json({
          ...currentUser,
          permissions: currentUser.permissions.filter((p) => p !== "records.bulk"),
        }),
      ),
    );
    const user = userEvent.setup();
    render();
    await tick(user, 1);

    // The dataset allows single edits and deletes; acting on a selection is
    // its own permission, and the server would answer 403.
    expect(await screen.findByTestId("bulk-update")).toBeDisabled();
    expect(screen.getByTestId("bulk-delete")).toBeDisabled();
  });
});

describe("a reader who may not write", () => {
  it("is shown the refusal on the control, not after confirming", async () => {
    // Refused on the *catalogue*, which is where the server publishes its
    // answer for this caller — the same source `useRecordEditing` reads, so a
    // page cannot offer a single delete and refuse a bulk one.
    server.use(
      http.get("/platform/api/explorer/catalog", () =>
        HttpResponse.json({
          ...explorerCatalogue,
          items: explorerCatalogue.items.map((item) =>
            item.key === "order" ? { ...item, can_edit: false, can_delete: false } : item,
          ),
        }),
      ),
    );
    const user = userEvent.setup();
    render();
    await tick(user, 1);

    expect(await screen.findByTestId("bulk-delete")).toBeDisabled();
    expect(screen.getByTestId("bulk-update")).toBeDisabled();
  });

  it("says when the dataset has no field a bulk change could set", async () => {
    server.use(
      http.get("/platform/api/explorer/catalog", () =>
        HttpResponse.json({
          ...explorerCatalogue,
          items: explorerCatalogue.items.map((item) =>
            item.key === "order"
              ? { ...item, fields: item.fields.map((field) => ({ ...field, editable: false })) }
              : item,
          ),
        }),
      ),
    );
    const user = userEvent.setup();
    render();
    await tick(user, 1);

    // Permitted, but there is nothing to set — a different refusal, and one a
    // reader would otherwise read as a permission problem (§76).
    expect(await screen.findByTestId("bulk-update")).toBeDisabled();
    expect(screen.getByTestId("bulk-delete")).toBeEnabled();
  });
});
