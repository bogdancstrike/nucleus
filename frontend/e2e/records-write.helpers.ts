/** Helpers for `records-write.spec.ts`, kept apart so the spec reads as its tests. */

import { expect, type Locator, type Page } from "@playwright/test";
import { signIn } from "./auth";


/**
 * Where each card was before this file moved it.
 *
 * Restored unconditionally, because putting it back at the end of the happy
 * path is not putting it back: a run that failed in between left the task in
 * the lane it had been dragged to, and `NEW` lost one task per failed run
 * until it held none — after which every run failed for want of a card to
 * drag, taking another one with it.
 */
export const moved: { reference: string; from: string }[] = [];

/** The number in a lane's header pill, which the server counted. */
export async function laneCount(page: Page, status: string): Promise<number> {
  // A lane with a work-in-progress limit shows its count as "12/10" in the
  // limit badge instead of the plain pill; the count is the part before "/".
  const pill = page.getByTestId(`lane-${status}`).locator(".nu-lane-count, .nx-pl-wip").first();
  const text = (await pill.textContent()) ?? "0";
  return Number(text.split("/")[0]!.replace(/[^\d]/g, ""));
}

/**
 * Wait for the board to have its counts before measuring anything.
 *
 * The lanes render as soon as the vocabulary is known, and their pills fill in
 * when the per-lane queries answer. Reading a baseline in that gap gives zero,
 * and every later assertion is then measured against a number that was never
 * true — which failed as "the write did not reach the database".
 */
export async function settledBoard(page: Page, status: string): Promise<number> {
  await expect(page.getByTestId("task-board")).toBeVisible();
  await expect
    .poll(() => laneCount(page, status), { timeout: 15_000 })
    .toBeGreaterThan(0);
  return laneCount(page, status);
}

/**
 * Drag a card onto a lane the way a person does: press, travel in steps so the
 * board sees the pointer cross the lanes, let go. There is no menu to move a
 * card any more — the drag is the way.
 */
export async function dragCard(page: Page, card: Locator, to: string): Promise<void> {
  const lane = page.getByTestId(`lane-${to}`);
  await lane.scrollIntoViewIfNeeded();
  await card.scrollIntoViewIfNeeded();
  // Measured *after* both scrolls: bringing one into view can move the other,
  // and coordinates taken before then press whichever card slid under them —
  // the second card in the lane went to review while the first was asserted.
  const from = await card.boundingBox();
  const target = await lane.boundingBox();
  if (!from || !target) throw new Error("card or lane not on screen");
  const start = { x: from.x + from.width / 2, y: from.y + 16 };
  const end = { x: target.x + target.width / 2, y: target.y + 80 };
  await page.mouse.move(start.x, start.y);
  await page.mouse.down();
  for (let step = 1; step <= 16; step += 1) {
    await page.mouse.move(
      start.x + ((end.x - start.x) * step) / 16,
      start.y + ((end.y - start.y) * step) / 16,
    );
  }
  await expect(lane).toHaveClass(/is-drop-target/);
  await page.mouse.up();
}

/** Move the first card of a lane by dragging it. */
export async function moveFirstCard(page: Page, from: string, to: string): Promise<string> {
  const first = page.getByTestId(`lane-${from}`).locator(".nu-task-card").first();
  const reference = ((await first.locator(".nu-task-ref").textContent()) ?? "").trim();
  // Held by its reference from here on, so a lane that refetches and reorders
  // under the test cannot swap in a different card.
  const card = page
    .getByTestId(`lane-${from}`)
    .locator(".nu-task-card")
    .filter({ has: page.locator(".nu-task-ref", { hasText: reference }) });
  // Recorded *before* the move, so the `afterEach` can put it back whatever
  // happens between here and the end of the test.
  moved.push({ reference, from });
  await dragCard(page, card, to);
  return reference;
}

/** Edit the open record's priority through the declared form. */
export async function setPriority(page: Page, priority: string): Promise<void> {
  // Dismiss anything still hanging over the page first. An AntD dropdown is
  // rendered at the body root and outlives the element that opened it, so a
  // menu from a step or a test before this one sits above the Edit button —
  // and `toBeEnabled()` on the button is satisfied while the overlay is still
  // eating the click. Playwright then retries for the full minute and reports
  // "Edit was never clickable", which reads as a product bug and is not one.
  await page.keyboard.press("Escape");
  await expect(page.locator(".ant-dropdown:not(.ant-dropdown-hidden)")).toHaveCount(0);

  await page.getByTestId("record-edit").click();
  const drawer = page.getByRole("dialog");
  // The selector, not the search input inside it: with a value already chosen
  // the rendered label sits on top of the input and swallows the click.
  await drawer.locator(".ant-form-item").filter({ hasText: "Priority" })
    .locator(".ant-select-selector").click();
  // The dropdown option, not the closed select's own label: AntD gives both the
  // same `title`, so this matches twice as soon as the value being chosen is
  // already the current one — which is the state a re-run leaves behind.
  await page.locator(".ant-select-item-option").filter({ hasText: priority }).first().click();
  await drawer.getByTestId("record-form-save").click();
  await expect(drawer).toBeHidden();
}

/**
 * Create a task of this suite's own and open it.
 *
 * Not "the first card on the board": the board spec moves that one between
 * lanes at the same time, and two specs editing one row produce failures that
 * look like product bugs. Creating one also exercises the path a reader takes
 * to get here.
 */
export async function openScratchTask(page: Page, title: string): Promise<void> {
  await signIn(page, "admin", "/tasks");
  await page.getByRole("button", { name: /New task/ }).click();
  const drawer = page.getByRole("dialog");
  await drawer.getByLabel("Title").fill(title);
  await drawer.getByTestId("record-form-save").click();
  await expect(page.getByTestId("task-checklist")).toBeVisible();
}

/** Remove it again, so the seeded dataset ends where it started. */
export async function deleteTask(page: Page, title: string): Promise<void> {
  // Close whatever layer is open first — `Esc` closes the topmost one (§54),
  // and an open profile menu covers the header actions underneath it.
  await page.keyboard.press("Escape");
  await page.getByRole("button", { name: /Delete/ }).first().click();
  await page.getByRole("dialog").getByRole("button", { name: "Delete" }).click();
  await expect(page.getByTestId("task-board")).toBeVisible();
  await expect(page.getByText(title)).toHaveCount(0);
}
