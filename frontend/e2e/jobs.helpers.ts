/** Helpers for `jobs.spec.ts`, kept apart so the spec reads as its tests. */

import { expect } from "@playwright/test";


/** The table's real rows: AntD's empty state is a `tbody tr` too. */
export function rows(page: import("@playwright/test").Page) {
  return page.getByTestId("jobs-table").locator("tbody tr[data-row-key]");
}

/**
 * Press a confirmation, once its popover has stopped moving.
 *
 * AntD's Popconfirm zooms in, and Playwright refuses to click a target it
 * considers unstable — "element is not stable", after sixty seconds of
 * retrying. Waiting for the animations rather than sleeping is the same
 * approach the accessibility checks here already take.
 */
export async function confirm(page: import("@playwright/test").Page, label: string) {
  const button = page.getByRole("button", { name: label, exact: true });
  await expect(button).toBeVisible();
  await page.waitForFunction(() =>
    document.getAnimations().every((animation) =>
        // An infinite animation (the Live dot's pulse) never stops; it is decoration, not a transition.
        animation.playState !== "running" || animation.effect?.getTiming().iterations === Infinity),
  );
  await button.click();
}
