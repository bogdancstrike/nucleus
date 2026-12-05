import { expect, test, type Page } from "@playwright/test";

import { signIn } from "./auth";
import { RULE, chooseOption } from "./query";

/**
 * Data Explorer against the real stack (§4, §6, §51).
 *
 * The advanced builder is the one feature no other test level can vouch for:
 * it is a third-party editor configured from a catalogue the API publishes, and
 * every way it has broken so far was invisible to unit tests. Adding a rule
 * silently did nothing, because the tree round-tripped through the URL and the
 * library discards empty rules on load. Operator dropdowns came up empty,
 * because the operators were translated globally instead of per widget type.
 * Rules rendered as unstyled stacked boxes, because the library's stylesheet is
 * scoped under a wrapper the host application has to render. Each of those
 * builds, typechecks and passes a component test.
 *
 * So this suite drives the editor the way a person does, and asserts on what
 * they would see: the number of matches, the sentence in the query inspector,
 * and the same rows after a reload.
 */

async function openAdvanced(page: Page): Promise<void> {
  await page.getByTestId("open-rules").click();
  await expect(page.getByRole("button", { name: "Add a condition" })).toBeVisible();
}

/**
 * The number of matches, once it belongs to the question currently on screen.
 *
 * The page marks itself "Updating…" from the keystroke rather than from the
 * request, so waiting for that to clear covers both the debounce and the fetch.
 * Reading the tag without it returns the answer to the previous question, which
 * is how a passing assertion here would mean nothing.
 */
async function matchCount(page: Page): Promise<number> {
  await expect(page.getByTestId("explorer-settling")).toBeHidden();
  const text = await page.getByTestId("explorer-match-count").innerText();
  return Number(text.replace(/[^\d]/g, ""));
}

/**
 * The first row's reference ("TSK-00042"). Not simply the first cell: that is
 * the row's selection checkbox, whose text is empty.
 */
async function firstReference(page: Page): Promise<string> {
  const cell = page.getByRole("cell").filter({ hasText: /^[A-Z]+-\d+$/ }).first();
  await expect(cell).toBeVisible();
  return (await cell.innerText()).trim();
}

/** Build the nth rule in the open editor as `Status = <value>`. */
async function addStatusRule(page: Page, value: string, index = 0): Promise<void> {
  await page.getByRole("button", { name: "Add a condition" }).click();
  await page.locator(RULE.field).nth(index).click();
  await chooseOption(page, "Status");
  await page.locator(RULE.value).nth(index).click();
  await chooseOption(page, value);
}

test.describe("Data Explorer", () => {
  test.beforeEach(async ({ page }) => signIn(page, "admin", "/explore"));

  test("a row opens beside the list rather than instead of it (§64)", async ({ page }) => {
    // Read after the first result lands: before it, the only cell in the table
    // is the empty state, and every later step then looks for that.
    await matchCount(page);
    const reference = await firstReference(page);

    // A cell, not the row: the row is wider than the viewport, so clicking its
    // centre lands wherever the horizontal scroll happens to have put it.
    await page.getByRole("cell", { name: reference, exact: true }).click();

    const preview = page.getByRole("dialog");
    await expect(preview).toBeVisible();
    // Every declared field, not only the visible columns.
    await expect(preview.getByText("Estimate (hours)")).toBeVisible();
    // The heading and the Reference row both name it; one is enough.
    await expect(preview.getByText(reference, { exact: true }).first()).toBeVisible();

    // The list is still there behind it, at the same place.
    await page.keyboard.press("Escape");
    await expect(preview).toBeHidden();
    await expect(page.getByRole("cell", { name: reference, exact: true })).toBeVisible();
  });

  test("the scanning modes load more rather than paginate (§52)", async ({ page }) => {
    await page.getByTestId("view-mode").getByText("Cards", { exact: true }).click();
    await expect.poll(() => matchCount(page)).toBeGreaterThan(25);

    const cards = page.locator(".nu-result--cards");
    await expect(cards).toHaveCount(25);
    await page.getByRole("button", { name: "Load more" }).click();

    // Appended, not replaced: the reader keeps what they had already read.
    await expect(cards).toHaveCount(50);
  });

  test("results can be sectioned by a field, counted against the whole result (§6)", async ({ page }) => {
    const total = await matchCount(page);
    await page.getByTestId("view-mode").getByText("List", { exact: true }).click();

    await page.getByTestId("group-select").click();
    await chooseOption(page, "Group by status");

    const headings = page.locator(".nu-result-section-head");
    await expect(headings.first()).toBeVisible();
    // Sections count their share of the whole result, not the rows on screen,
    // so the parts add up to the total however few have been loaded.
    const counts = await headings.allInnerTexts();
    const shares = counts.map((text) => Number(text.match(/of ([\d,]+)/)?.[1]?.replace(/,/g, "") ?? 0));
    const loaded = counts.map((text) => Number(text.match(/^\D*(\d+)/)?.[1] ?? 0));
    const summed = shares.map((share, index) => share || loaded[index] || 0);
    expect(summed.reduce((a, b) => a + b, 0)).toBe(total);
  });

  test("the preview opens the record's connections (§50)", async ({ page }) => {
    await matchCount(page);
    const reference = await firstReference(page);
    await page.getByRole("cell", { name: reference, exact: true }).click();

    await page.getByRole("button", { name: "Show connections" }).click();

    await expect(page).toHaveURL(/\/find\/relationships\?resource=task&id=/);
    await expect(page.getByRole("heading", { name: reference })).toBeVisible();
  });

  test("another dataset brings its own fields", async ({ page }) => {
    // The dataset is chosen at the top of the Rules drawer: "Find [Devices] where".
    await openAdvanced(page);
    await page.getByTestId("dataset-select").click();
    await chooseOption(page, /^Devices/);

    await expect(page.getByRole("columnheader", { name: "Serial" })).toBeVisible();
    await page.getByRole("button", { name: "Add a condition" }).click();
    await page.locator(RULE.field).first().click();
    // The list is virtualised, so a field far down it is found by searching.
    await page.keyboard.type("Battery");

    // Declared by the device resource, and by no other.
    await chooseOption(page, "Battery percent");
    await expect(page.locator(".rule--field").first()).toContainText("Battery percent");
  });

  test("drags a rule out of a group, and back walks out of the drawers", async ({ page }) => {
    await openAdvanced(page);
    await addStatusRule(page, "Blocked");
    await page.getByRole("button", { name: "Add a group" }).first().click();
    await page.locator(RULE.field).nth(1).click();
    await chooseOption(page, "Status");
    await page.locator(RULE.value).nth(1).click();
    await chooseOption(page, "Cancelled");

    // The rule inside the group is dragged above the first one, into the root.
    const grips = page.getByRole("button", { name: "Drag to move this rule" });
    const lines = page.locator(".nx-fd-cb-group.is-root > .nx-fd-cb-line");
    await grips.nth(1).dragTo(lines.nth(0), { targetPosition: { x: 200, y: 4 } });
    await expect(page.getByTestId("query-inspector")).toHaveText(/^Status = 'CANCELLED'/);

    // Rules → Saved searches → back → Rules → back → the page.
    await page.getByRole("button", { name: "Load a saved search" }).click();
    await expect(page.getByTestId("saved-back")).toBeVisible();
    await page.goBack();
    await expect(page.getByRole("button", { name: "Load a saved search" })).toBeVisible();
    await page.goBack();
    await expect(page.getByRole("button", { name: "Load a saved search" })).toBeHidden();
    expect(new URL(page.url()).searchParams.get("panel")).toBeNull();
  });});
