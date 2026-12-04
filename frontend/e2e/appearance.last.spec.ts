import { expect, test, type Page } from "@playwright/test";

import { signIn } from "./auth";

/**
 * Appearance is stored per user on the server (§40), so these tests inherit
 * whatever the previous run left behind. Each therefore reads the current
 * value, switches to the other one and switches back at the end, rather than
 * assuming a starting state.
 *
 * Run after everything else (the `last` project): they change the shared
 * admin's theme and density, and the axe and legibility specs running beside
 * them measured whichever theme this happened to have left — the board was
 * audited in dark mode on one run and light on the next.
 */
test.describe.configure({ mode: "serial" });
test.beforeEach(async ({ page }) => signIn(page));

/** Picks a palette command by its exact wording. */
async function command(page: Page, wording: string): Promise<void> {
  await page.getByRole("button", { name: /Open the command palette/ }).click();
  await page.getByText(wording, { exact: true }).click();
}

test("density survives a reload", async ({ page }) => {
  const html = page.locator("html");
  // One of compact, middle and comfortable; the palette offers the other two.
  const original = (await html.getAttribute("data-density")) ?? "middle";
  const target = original === "compact" ? "comfortable" : "compact";

  await command(page, `Use ${target} density`);
  await expect(html).toHaveAttribute("data-density", target);
  try {
    await page.reload();
    await expect(html).toHaveAttribute("data-density", target);
  } finally {
    await command(page, `Use ${original} density`);
    await expect(html).toHaveAttribute("data-density", original);
  }
});

test("the theme survives a reload and reaches the document", async ({ page }) => {
  const html = page.locator("html");
  const original = (await html.getAttribute("data-theme")) === "dark" ? "dark" : "light";
  const target = original === "dark" ? "light" : "dark";

  await command(page, `Switch to the ${target} theme`);
  await expect(html).toHaveAttribute("data-theme", target);
  try {
    await page.reload();
    await expect(html).toHaveAttribute("data-theme", target);
    // The browser paints form controls and scrollbars from this, so a dark page
    // with a white scrollbar means it was never set.
    await expect(html).toHaveCSS("color-scheme", target);
  } finally {
    await command(page, `Switch to the ${original} theme`);
    await expect(html).toHaveAttribute("data-theme", original);
  }
});
