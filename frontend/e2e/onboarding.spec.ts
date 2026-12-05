import { expect, test } from "@playwright/test";

import { signIn } from "./auth";

/**
 * Getting started (§38): the tour is the whole page — no checklist tab — and
 * the assistant's stop draws several live example answers.
 */

test.describe.configure({ mode: "serial" });

test("the page is the tour, and the Home checklist is switched from its header", async ({ page }) => {
  await signIn(page, "admin", "/onboarding");
  await expect(page.getByTestId("guided-tour")).toBeVisible();
  await expect(page.getByTestId("onboarding-tabs")).toHaveCount(0);
  const hide = page.getByTestId("hide-card");
  const restore = page.getByTestId("restore-card");
  await expect(hide.or(restore)).toBeVisible();
  if (await restore.count()) await restore.click();
  await hide.click();
  await expect(restore).toBeVisible();
  await restore.click();
  await expect(hide).toBeVisible();
});

test("the assistant's stop shows a working calculator, a form, a dashboard and places", async ({ page }) => {
  await signIn(page, "admin", "/onboarding?stop=assistant");
  const preview = page.getByTestId("guide-ai-preview");
  await expect(preview).toHaveAttribute("data-example", "calculator");
  await expect(preview.getByText("Your assumptions")).toBeVisible();
  await expect(page.getByTestId("guide-when")).toBeVisible();
  await expect(page.getByTestId("guide-example")).toContainText("4,200 tickets");
  for (const [label, text] of [["Form", "New equipment request"], ["Dashboard", "Sales this quarter"], ["Places", "European offices"], ["Charts", "Orders by channel"]] as const) {
    await page.getByTestId("guide-preview-pick").getByText(label, { exact: true }).click();
    await expect(preview.getByText(text).first()).toBeVisible();
  }
});
