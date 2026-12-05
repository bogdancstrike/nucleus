/** Helpers for `organizations.spec.ts`, kept apart so the spec reads as its tests. */

import { expect } from "@playwright/test";
import { apiAs, namespaced } from "./api";


/**
 * Press a confirmation once its popover has stopped moving.
 *
 * AntD's Popconfirm zooms in, and Playwright refuses to click a target it
 * considers unstable. Waiting for the animations rather than sleeping is what
 * the accessibility checks here already do.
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

/** Retire a department by id, whatever happened to the test that made it. */
export async function sweep(ids: string[]) {
  const api = await apiAs("admin");
  // Deepest first: a parent cannot be retired while a child is inside it.
  for (const id of [...ids].reverse()) {
    await api.delete(namespaced(`/admin/departments/${id}`));
  }
}
