/** Helpers for `files.spec.ts`, kept apart so the spec reads as its tests. */

import { expect, type Page } from "@playwright/test";


export const CONTENT = "# Playwright upload\n\nWritten straight to object storage.\n";


/**
 * Open the first folder the rail says has files in it.
 *
 * The page opens on the first folder, and that may hold only subfolders —
 * `/archive` keeps its files by year — so a list expected to have rows has to
 * be one that does.
 */
export async function openStockedFolder(page: Page): Promise<void> {
  const stocked = page
    .getByTestId("folder-tree")
    .locator(".nu-folder-node")
    .filter({ has: page.locator(".ant-typography", { hasText: /^[1-9]\d*$/ }) })
    .first();
  await expect(stocked).toBeVisible();
  await stocked.click();
}
