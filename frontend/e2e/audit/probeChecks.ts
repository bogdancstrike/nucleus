/** Accessibility through axe, and opening every overlay a page offers so the sweep can measure it. */

import AxeBuilder from "@axe-core/playwright";
import type { Page } from "@playwright/test";

export async function axe(page: Page, include?: string): Promise<string[]> {
  let builder = new AxeBuilder({ page }).withTags(["wcag2a", "wcag2aa", "wcag21a", "wcag21aa"]);
  if (include) builder = builder.include(include);
  const result = await builder.analyze();
  return result.violations.map(
    (violation) =>
      `${violation.id} (${violation.impact}): ${violation.nodes
        .slice(0, 4)
        .map((node) => node.target.join(" "))
        .join(" | ")}${violation.nodes.length > 4 ? ` +${violation.nodes.length - 4}` : ""}`,
  );
}

/** The overlays antd draws, open right now. */
export const OVERLAY =
  ".ant-modal-wrap:not([style*='display: none']) .ant-modal, .ant-drawer-open .ant-drawer-content-wrapper, .ant-dropdown:not(.ant-dropdown-hidden), .ant-select-dropdown:not(.ant-select-dropdown-hidden), .ant-popover:not(.ant-popover-hidden), .ant-picker-dropdown:not(.ant-picker-dropdown-hidden)";

/** Antd's overlays plus any of the product's own dialogs (palette, sheets, tour). */
export const ANY_OVERLAY = `${OVERLAY}, [role="dialog"]:visible, [cmdk-input]:visible, .nx-sheet:visible`;

export async function openOverlays(page: Page): Promise<number> {
  return page.locator(ANY_OVERLAY).count();
}
