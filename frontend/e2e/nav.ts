import type { Locator, Page } from "@playwright/test";

/**
 * A destination in the sidebar (or a phone's tab bar): a link inside the
 * landmark named "Main". The glass shell renders links rather than AntD menu
 * items, so `getByRole("menuitem")` finds nothing there any more.
 *
 * A name given as a string matches exactly, allowing for the badge count
 * some items carry ("Tickets 12") so a test does not depend on the demo's
 * unread totals.
 */
export function navLink(page: Page, name: string | RegExp): Locator {
  const pattern =
    typeof name === "string"
      ? new RegExp(`^${name.replace(/[.*+?^${}()|[\]\\]/g, "\\$&")}(\\s*\\d+)?$`)
      : name;
  return page.getByRole("navigation", { name: "Main" }).getByRole("link", { name: pattern });
}
