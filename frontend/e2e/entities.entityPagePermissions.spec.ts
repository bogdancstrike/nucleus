import { expect, test, type Page } from "@playwright/test";

import { signIn, storageStateFor } from "./auth";

/**
 * The header's Export control.
 *
 * Scoped to the list's toolbar on purpose: a seeded ticket is called "Export
 * finishes but the file is empty", and an unscoped name match picks it up.
 */
function exportButton(page: Page) {
  return page.locator(".nx-rec-toolbar").getByRole("button", { name: /Export/ });
}

test.describe("entity page permissions", () => {
  test.use({ storageState: storageStateFor("viewer") });

  test("a reader without export rights is told, not silently given nothing", async ({ page }) => {
    await signIn(page, "viewer", "/tickets");
    await expect(page.getByRole("heading", { name: "Tickets" })).toBeVisible();

    await exportButton(page).click();
    await page.getByText("CSV — for a spreadsheet").click();

    // The refusal is the server's, and it names the permission.
    await expect(page.getByText(/do not have permission to export/)).toBeVisible();
  });
});

/**
 * A list says how old it is, and the reader decides how often it is re-asked
 * (§53).
 *
 * The claim a component test cannot make: the refresh really goes back to the
 * database and the answer on screen is replaced by a *new* one — and that a
 * chosen interval outlives a reload, because it is the reader's habit rather
 * than a setting of the page's.
 */
test.describe("what a manager does with the ledger", () => {
  // That persona's stored session, so `signIn` replays a cookie rather than
  // re-authenticating — and so the page is really the manager rather than the
  // administrator the project's own storage state carries.
  test.use({ storageState: storageStateFor("manager") });

/**
 * The ledger can be peeked at without being left (§64).
 *
 * A ledger is scanned — "which order is this refund about" — and the answer is
 * three fields, which is not worth losing a reader's place in forty thousand
 * rows for. The row still opens the record page, because an order somebody is
 * going to *work on* deserves the page. The peek is a URL, like the
 * explorer's, so it can be sent with the filters that found it.
 */
test("an order can be looked at without leaving the ledger, and the peek is a link", async ({
  page,
}) => {
  // `payment_status`, not `status`: PAID is how an order was paid for, and
  // its status is where it is in the pipeline (§7).
  await signIn(page, "manager", "/orders?f.payment_status=PAID");
  const row = page.locator(".ant-table-row").first();
  await expect(row).toBeVisible();

  // The reference comes off the peek control's own label rather than the
  // first cell — that one is the selection tick box.
  const peek = page.getByRole("button", { name: /^Preview ORD-/ }).first();
  const reference = ((await peek.getAttribute("aria-label")) ?? "").replace("Preview ", "");
  await peek.click();

  // The drawer, and the ledger still behind it with its filter intact.
  const drawer = page.getByRole("dialog");
  await expect(drawer).toContainText(reference);
  await expect(page.getByTestId("entity-total")).toBeVisible();
  await expect(page).toHaveURL(/f\.payment_status=PAID/);
  await expect(page).toHaveURL(/preview=/);

  // Deep-linked: the same address, opened cold, opens the same peek.
  const address = page.url();
  await page.goto("/home");
  await page.goto(address);
  await expect(page.getByRole("dialog")).toContainText(reference);

  // And Escape closes it, leaving the list — not the record page.
  await page.keyboard.press("Escape");
  await expect(page.getByRole("dialog")).toBeHidden();
  await expect(page).toHaveURL(/\/orders/);
});

test("a list refreshes on the reader's own schedule and says when it last did", async ({
  page,
}) => {
  await signIn(page, "manager", "/orders");
  await expect(page.getByTestId("entity-total")).toBeVisible();

  const age = page.getByTestId("refreshed-at");
  await expect(age).toContainText(/Refreshed|Refreshing/);

  // Counted at the network, so this is the request going out again rather
  // than a label being redrawn.
  let asked = 0;
  page.on("request", (request) => {
    if (request.url().includes("/explorer/query")) asked += 1;
  });

  await page.getByTestId("refresh-now").click();
  await expect.poll(() => asked, { timeout: 10_000 }).toBeGreaterThan(0);

  // The interval is chosen from the split control's menu, and remembered
  // across a reload — per dataset, so the ledger's habit is not the queue's.
  await page.locator(".nu-refresh").getByRole("button", { name: /down/ }).click();
  await page.getByRole("menuitem", { name: "Every 30s" }).click();
  await expect(page.getByTestId("refresh-now")).toContainText("30s");

  await page.reload();
  await expect(page.getByTestId("refresh-now")).toContainText("30s");
  await page.goto("/tickets");
  await expect(page.getByTestId("refresh-now")).toContainText("Refresh");

  // Put it back, so the rest of the suite reads a page nobody is polling.
  await page.goto("/orders");
  await page.locator(".nu-refresh").getByRole("button", { name: /down/ }).click();
  await page.getByRole("menuitem", { name: "Off" }).click();
  await expect(page.getByTestId("refresh-now")).toContainText("Refresh");
});
});
