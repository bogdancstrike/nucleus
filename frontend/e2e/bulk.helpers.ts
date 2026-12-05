/** Helpers for `bulk.spec.ts`, kept apart so the spec reads as its tests. */

import { expect, type Page } from "@playwright/test";
import { apiAs, endpoint } from "./api";


/** A subject nothing else in the suite matches, so the filter is this test's. */
export const TAG = `zzbulk${Date.now()}`;

/** Tickets this file made, removed however the test ended. */
export const made: string[] = [];

/** Three tickets sharing a subject nothing else matches. */
export async function scratch(count = 3): Promise<string[]> {
  const api = await apiAs("admin");
  const ids: string[] = [];
  try {
    for (let index = 0; index < count; index += 1) {
      const response = await api.post(endpoint("/records/ticket"), {
        data: {
          subject: `${TAG} ${index}`,
          description: "Created by the bulk end-to-end suite.",
          status: "OPEN",
          priority: "NORMAL",
          severity: "MINOR",
          category: "SUPPORT",
          channel: "EMAIL",
        },
      });
      expect(response.status(), await response.text()).toBe(201);
      const body = (await response.json()) as { id: string };
      ids.push(body.id);
      made.push(body.id);
    }
  } finally {
    await api.dispose();
  }
  return ids;
}

/**
 * The tick box on one data row, and the one in the header.
 *
 * By row rather than by `.ant-table-tbody .ant-checkbox-input`: the queue has
 * a fixed-left selection column, so that selector also matches the header's
 * "Select all" — which is then intercepted by the sticky header cell sitting
 * over it, and the failure reads as a timeout on a visible, enabled element.
 */
export function rowBox(page: Page, index = 0) {
  return page.locator("tr.ant-table-row").nth(index).locator(".ant-checkbox-input");
}

export function allBox(page: Page) {
  return page.getByRole("checkbox", { name: "Select all" });
}

/**
 * Choose a field and a value in the bulk dialog.
 *
 * `.ant-select-item-option` filtered by text, the way every other spec here
 * picks an option: `getByRole("option")` also resolves rc-select's hidden
 * measure item, and clicking that waits sixty seconds for something that is
 * never visible.
 */
export async function choose(page: Page, field: string, value: string) {
  await page.getByTestId("bulk-field").click();
  await page.locator(".ant-select-item-option").filter({ hasText: field }).first().click();
  await page.getByTestId("bulk-value").click();
  await page.locator(".ant-select-item-option").filter({ hasText: value }).first().click();
}

/** Narrow the queue to this file's tickets and wait for the count to settle. */
export async function onlyOurs(page: Page, expected: number) {
  await page.goto(`/tickets?q=${TAG}`);
  await expect(page.getByTestId("ticket-queue")).toBeVisible();
  // The header's count is the server's over the whole filtered set, which is
  // the number the bulk bar has to agree with. It reads "3 of 53" — matched of
  // the dataset — so only the first half is this file's to assert. It sits
  // beside the title rather than inside the `h1` since the glass redesign.
  await expect(page.getByTestId("entity-total")).toContainText(
    new RegExp(`${expected} of \\d+`),
  );
}
