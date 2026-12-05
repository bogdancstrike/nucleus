import { expect, test, type Page } from "@playwright/test";

import { TOURS, type TourStop } from "../src/app/tours";
import { storageStateFor } from "./auth";
import { pinTheme, settle, VIEWPORTS, type Device } from "./audit/probe";

/**
 * Every page's tour, walked on every device, with the spotlight checked
 * against the thing it is explaining (§77).
 *
 * The tour "worked on some pages and not others", and where it worked the
 * highlight sat a zoom-factor away from the control. This walks each tour the
 * way a reader does — Help, Take the tour, Next — and at every stop compares
 * the hole cut in the mask with the target's own box, and keeps the popover on
 * screen and off the thing it describes.
 *
 * A tour that is not offered (every target missing for this role, or the
 * page draws none of them) is allowed — the runner refuses to start it. A tour
 * that *starts* must be right.
 */

test.describe.configure({ mode: "parallel" });
test.use({ storageState: storageStateFor("admin") });
test.beforeEach(async ({ context }) => pinTheme(context, "light"));

/** AntD cuts the hole this far outside the target. */
const GAP = 6;
/** How far the hole may sit from where it should, in screen pixels. */
const SLACK = 4;

const DEVICES: Device[] = ["pc", "tablet", "phone"];
const ROUTES = Object.keys(TOURS).filter((route) => !process.env["TOURS_ONLY"] || process.env["TOURS_ONLY"].split(",").includes(route));

/** Press Help the way this device offers it; false when no tour starts. */
async function startTour(page: Page, device: Device): Promise<boolean> {
  if (device === "phone") {
    await page.getByRole("button", { name: "More navigation" }).click();
    const help = page.locator(".nx-sheet [data-testid='page-tour']");
    if (!(await help.isVisible().catch(() => false))) return false;
    await help.click();
  } else {
    const help = page.locator("[data-testid='page-tour']:visible").first();
    if (await help.isDisabled()) return false;
    await help.click();
    const take = page.getByTestId("help-take-tour");
    if (await take.isVisible({ timeout: 1500 }).catch(() => false)) {
      if (await take.isDisabled()) return false;
      await take.click();
    }
  }
  return page
    .locator(".ant-tour:not(.ant-tour-hidden)")
    .waitFor({ state: "visible", timeout: 4000 })
    .then(() => true)
    .catch(() => false);
}

type Box = { left: number; top: number; right: number; bottom: number };

/** The hole in the mask and the target it was cut for, in screen pixels. */
async function geometry(page: Page, stop: TourStop) {
  return page.evaluate((target) => {
    const box = (r: DOMRect) => ({ left: r.left, top: r.top, right: r.right, bottom: r.bottom });
    const svg = document.querySelector<SVGSVGElement>(".ant-tour-mask svg");
    const cut = svg?.querySelector("mask rect:not(:first-child)");
    let hole: Box | null = null;
    if (svg && cut) {
      // The mask's rect has no box of its own (it lives in <defs>); its
      // attributes are in the SVG's CSS pixels, scaled to the screen by
      // whatever zoom the layer is under.
      const frame = svg.getBoundingClientRect();
      const scale = frame.width / parseFloat(getComputedStyle(svg).width);
      const at = (name: string) => parseFloat(cut.getAttribute(name) ?? "0") * scale;
      hole = { left: frame.left + at("x"), top: frame.top + at("y"), right: frame.left + at("x") + at("width"), bottom: frame.top + at("y") + at("height") };
    }
    const element = [...document.querySelectorAll<HTMLElement>(`[data-testid="${target}"]`)].find((e) => e.getBoundingClientRect().width > 0);
    const popover = document.querySelector(".ant-tour:not(.ant-tour-hidden) .ant-tour-content");
    return {
      hole,
      target: element ? box(element.getBoundingClientRect()) : null,
      popover: popover ? box(popover.getBoundingClientRect()) : null,
      viewport: { width: window.innerWidth, height: window.innerHeight },
    };
  }, stop.target!);
}

const area = (b: Box) => Math.max(0, b.right - b.left) * Math.max(0, b.bottom - b.top);
const overlap = (a: Box, b: Box) =>
  area({ left: Math.max(a.left, b.left), top: Math.max(a.top, b.top), right: Math.min(a.right, b.right), bottom: Math.min(a.bottom, b.bottom) });

for (const device of DEVICES) {
  for (const route of ROUTES) {
    test(`${route} tour on ${device}`, async ({ page }) => {
      const stops = TOURS[route]!;
      await page.setViewportSize(VIEWPORTS[device]);
      await page.goto(route);
      await expect(page.locator(".nx-app")).toBeVisible({ timeout: 60_000 });
      await settle(page, 600);

      const started = await startTour(page, device);
      test.skip(!started, `no tour offered on ${route} (${device}) — nothing it names is on screen`);

      for (let step = 0; step < stops.length; step += 1) {
        await page.waitForTimeout(500);
        // The last stop's primary button is Finish, which closes the tour.
        if (!(await page.locator(".ant-tour:not(.ant-tour-hidden)").isVisible())) break;
        const title = (await page.locator(".ant-tour:not(.ant-tour-hidden) .ant-tour-title").textContent())?.trim();
        const stop = stops.find((candidate) => candidate.title === title);
        expect(stop, `the stop titled "${title}" belongs to ${route}`).toBeDefined();

        if (stop?.target) {
          const { hole, target, popover, viewport } = await geometry(page, stop);
          expect(target, `${stop.target} is on screen`).not.toBeNull();
          expect(hole, `a spotlight is cut for ${stop.target}`).not.toBeNull();
          const where = `${route} ${device} "${title}" → ${stop.target}`;
          expect.soft(Math.abs(hole!.left - (target!.left - GAP)), `${where}: left edge`).toBeLessThanOrEqual(SLACK);
          expect.soft(Math.abs(hole!.top - (target!.top - GAP)), `${where}: top edge`).toBeLessThanOrEqual(SLACK);
          expect.soft(Math.abs(hole!.right - (target!.right + GAP)), `${where}: right edge`).toBeLessThanOrEqual(SLACK);
          expect.soft(Math.abs(hole!.bottom - (target!.bottom + GAP)), `${where}: bottom edge`).toBeLessThanOrEqual(SLACK);
          // Scrolled into view: at least part of the target is on screen.
          expect.soft(target!.bottom > 0 && target!.top < viewport.height, `${where}: scrolled into view`).toBe(true);
          if (popover) {
            expect.soft(popover.left >= -1 && popover.right <= viewport.width + 1, `${where}: popover inside the width`).toBe(true);
            expect.soft(popover.top >= -1 && popover.bottom <= viewport.height + 1, `${where}: popover inside the height`).toBe(true);
            // Not over what it explains — unless the target fills most of the
            // screen, when there is nowhere else to put it.
            const visibleTarget = { ...target!, top: Math.max(0, target!.top), bottom: Math.min(viewport.height, target!.bottom) };
            if (area(visibleTarget) < viewport.width * viewport.height * 0.45) {
              expect.soft(overlap(popover, visibleTarget), `${where}: popover covers the target`).toBeLessThanOrEqual(area(visibleTarget) * 0.15);
            }
          }
        }

        const next = page.locator(".ant-tour:not(.ant-tour-hidden) .ant-tour-next-btn");
        if (!(await next.isVisible().catch(() => false))) break;
        await next.click();
      }
    });
  }
}
