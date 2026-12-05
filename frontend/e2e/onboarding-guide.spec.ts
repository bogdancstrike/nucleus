import { expect, test } from "@playwright/test";

import { storageStateFor } from "./auth";
import { collect, measure, pinTheme, settle, VIEWPORTS, type Device } from "./audit/probe";

/**
 * The tour of Nucleus on /onboarding, walked end to end on every device:
 * every stop reachable with Next, Back walking back (the button and the
 * browser's), progress kept across a reload, a page's own tour started from
 * its stop, and nothing in the console or wider than the screen on the way.
 */
test.describe.configure({ mode: "parallel" });
test.use({ storageState: storageStateFor("admin") });
test.beforeEach(async ({ context }) => pinTheme(context, "light"));

for (const device of ["pc", "tablet", "phone"] as Device[]) {
  test(`the guide walks end to end on ${device}`, async ({ page }) => {
    await page.setViewportSize(VIEWPORTS[device]);
    const found = collect(page);
    // Live toasts from other activity on a shared server land over the
    // buttons on a phone; they are not what this walks.
    await page.addInitScript(() => {
      document.addEventListener("DOMContentLoaded", () => {
        const style = document.createElement("style");
        style.textContent = ".ant-notification { display: none !important; }";
        document.head.append(style);
      });
    });
    const current = page.getByTestId("guide-current");
    await page.goto("/onboarding");
    await expect(current).toBeVisible({ timeout: 30_000 });
    await page.evaluate(() => Object.keys(localStorage).filter((key) => key.startsWith("nucleus.guide.")).forEach((key) => localStorage.removeItem(key)));
    await page.goto("/onboarding");
    await expect(current).toBeVisible({ timeout: 30_000 });
    await settle(page, 400);

    const titles: string[] = [];
    for (let i = 0; i < 40; i += 1) {
      titles.push((await page.getByTestId("guide-stop-title").textContent())!.trim());
      const layout = await measure(page);
      expect.soft(layout.horizontalOverflow, `${device} stop ${i + 1}: horizontal overflow`).toBeNull();
      const next = page.getByTestId("guide-next");
      if (!(await next.isVisible())) break;
      await next.click();
    }
    expect(titles.length).toBeGreaterThan(3);
    expect(new Set(titles).size).toBe(titles.length);
    await expect(page.getByTestId("guide-done")).toBeVisible();

    await page.getByTestId("guide-back").click();
    await expect(page.getByTestId("guide-stop-title")).toHaveText(titles.at(-2)!);
    await page.goBack();
    await expect(page.getByTestId("guide-stop-title")).toHaveText(titles.at(-1)!);

    // Progress survives a reload.
    await page.reload();
    await expect(page.getByText(new RegExp(`${titles.length - 1} of ${titles.length} seen|${titles.length} of ${titles.length} seen`))).toBeVisible();

    // A stop's page tour opens that page with its tour running.
    await page.getByTestId("guide-restart").click();
    await page.getByTestId("guide-page-tour").first().click();
    await expect(page.locator(".ant-tour:not(.ant-tour-hidden)")).toBeVisible({ timeout: 10_000 });
    expect(page.url()).not.toContain("tour=1");

    expect.soft(found.console, "console").toEqual([]);
  });
}
