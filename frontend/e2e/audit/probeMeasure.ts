/** Measuring a rendered page for the layout sweep: overflow, clipping, overlap and tap targets. */

import type { Page } from "@playwright/test";

export type Layout = {
  horizontalOverflow: string | null;
  clipped: string[];
  small: string[];
  overlaps: string[];
  corners: string[];
  /** Content that runs out of the bottom of the card or glass panel it sits in. */
  spills: string[];
  cls: number;
  shifts: string[];
};

/**
 * The geometric checks, run in the page.
 *
 * - horizontal overflow of the document;
 * - text clipped without an ellipsis (an ellipsis is a decision; a cut is a bug);
 * - interactive controls smaller than 24×24 (WCAG 2.5.8), inline links in prose excepted;
 * - two interactive controls painted on top of each other;
 * - a square child painting into a rounded card's cut-off corner;
 * - content running out of the bottom of a card that does not clip it.
 */
export async function measure(page: Page, scope = "body", includeFloating = false): Promise<Layout> {
  return page.evaluate(([scopeSelector, withFloating]) => {
    const root = document.querySelector(scopeSelector) ?? document.body;
    const describe = (el: Element) => {
      const id = el.getAttribute("data-testid") ?? el.getAttribute("aria-label") ?? "";
      const cls = String((el as HTMLElement).className || "").split(/\s+/).filter(Boolean).slice(0, 2).join(".");
      const text = (el.textContent ?? "").trim().replace(/\s+/g, " ").slice(0, 40);
      return `${el.tagName.toLowerCase()}${cls ? "." + cls : ""}${id ? `[${id}]` : ""}${text ? ` "${text}"` : ""}`;
    };
    const visible = (el: Element) => {
      const r = el.getBoundingClientRect();
      if (r.width === 0 || r.height === 0) return false;
      const s = getComputedStyle(el);
      if (s.visibility === "hidden" || s.display === "none" || Number(s.opacity) === 0) return false;
      return !el.closest('[aria-hidden="true"], .ant-tooltip, .ant-select-selection-search, .ant-picker-input');
    };

    /** The part of an element its scrolling ancestors actually let through. */
    const shown = (el: Element): DOMRect => {
      let r = el.getBoundingClientRect();
      for (let p = el.parentElement; p && p !== document.body; p = p.parentElement) {
        const ps = getComputedStyle(p);
        if (ps.overflowX === "visible" && ps.overflowY === "visible") continue;
        const pr = p.getBoundingClientRect();
        const left = Math.max(r.left, pr.left);
        const top = Math.max(r.top, pr.top);
        const right = Math.min(r.right, pr.right);
        const bottom = Math.min(r.bottom, pr.bottom);
        r = new DOMRect(left, top, Math.max(0, right - left), Math.max(0, bottom - top));
      }
      return r;
    };

    const FLOATING = ".nx-ai-fab, .nx-tabs, .nx-tab, .nx-tabbar";
    const doc = document.scrollingElement!;
    const horizontalOverflow =
      doc.scrollWidth > window.innerWidth + 1 ? `document is ${doc.scrollWidth}px wide in a ${window.innerWidth}px viewport` : null;

    const clipped: string[] = [];
    for (const el of root.querySelectorAll<HTMLElement>("h1,h2,h3,h4,h5,button,a,span,label,th,td,p,.ant-tag,.ant-typography")) {
      if (!visible(el) || el.children.length > 2) continue;
      if (!el.textContent?.trim()) continue;
      // antd scales an avatar's initials to fit (a transform, not a cut), and
      // screen-reader-only text is clipped on purpose.
      if (el.closest(".ant-avatar")) continue;
      const s = getComputedStyle(el);
      if (s.clipPath !== "none" || s.clip !== "auto" || el.clientWidth <= 1) continue;
      if (s.textOverflow === "ellipsis" || s.webkitLineClamp !== "none") continue;
      const overflowX = s.overflowX === "hidden" || s.overflowX === "clip";
      const overflowY = s.overflowY === "hidden" || s.overflowY === "clip";
      if (overflowX && el.scrollWidth > el.clientWidth + 2) clipped.push(`${describe(el)} cut horizontally (${el.scrollWidth}>${el.clientWidth})`);
      else if (overflowY && el.scrollHeight > el.clientHeight + 3 && s.whiteSpace !== "nowrap")
        clipped.push(`${describe(el)} cut vertically (${el.scrollHeight}>${el.clientHeight})`);
    }

    const interactive = [
      ...root.querySelectorAll<HTMLElement>(
        'button, a[href], [role="button"], [role="tab"], [role="menuitem"], [role="switch"], [role="checkbox"], input:not([type="hidden"]), .ant-select-selector, .ant-segmented-item',
      ),
    ].filter(visible);

    const small: string[] = [];
    for (const el of interactive) {
      const r = el.getBoundingClientRect();
      if (r.width >= 24 && r.height >= 24) continue;
      // Text links (inline in a sentence, or a line of text in a list) are
      // exempt from the target-size rule; a control drawn as a box is not.
      if (el.tagName === "A") {
        const as = getComputedStyle(el);
        const boxed = as.backgroundColor !== "rgba(0, 0, 0, 0)" || parseFloat(as.paddingTop) > 2;
        if (as.display === "inline" || (!boxed && r.height >= 16)) continue;
      }
      // The real input inside a styled checkbox/radio/switch is invisible by design.
      if (el.matches(".ant-checkbox-input, .ant-radio-input, input[type=file]")) continue;
      const parentInteractive = el.parentElement?.closest("button, a, [role=button], label");
      if (parentInteractive) {
        const pr = parentInteractive.getBoundingClientRect();
        if (pr.width >= 24 && pr.height >= 24) continue;
      }
      small.push(`${describe(el)} ${Math.round(r.width)}×${Math.round(r.height)}`);
    }

    const overlaps: string[] = [];
    const boxes = interactive
      .slice(0, 400)
      .map((el) => ({ el, r: shown(el) }))
      .filter(({ r }) => r.width > 0 && r.height > 0);
    for (let i = 0; i < boxes.length; i++) {
      for (let j = i + 1; j < boxes.length; j++) {
        const a = boxes[i]!;
        const b = boxes[j]!;
        if (a.el.contains(b.el) || b.el.contains(a.el)) continue;
        // Content scrolling under the floating chrome (the phone tab bar, the
        // assistant button) is the design; whether the *end* of a page can
        // clear it is measured separately, with the page scrolled to its end.
        if (!withFloating && (a.el.closest(FLOATING) || b.el.closest(FLOATING))) continue;
        const w = Math.min(a.r.right, b.r.right) - Math.max(a.r.left, b.r.left);
        const h = Math.min(a.r.bottom, b.r.bottom) - Math.max(a.r.top, b.r.top);
        if (w <= 4 || h <= 4) continue;
        // Only a real collision: the one on top must actually cover the other's centre.
        const cx = Math.max(a.r.left, b.r.left) + w / 2;
        const cy = Math.max(a.r.top, b.r.top) + h / 2;
        const hit = document.elementFromPoint(cx, cy);
        if (!hit) continue;
        const onA = a.el.contains(hit);
        const onB = b.el.contains(hit);
        if (onA === onB) continue;
        if (w * h < Math.min(a.r.width * a.r.height, b.r.width * b.r.height) * 0.25) continue;
        overlaps.push(`${describe(a.el)} ⟂ ${describe(b.el)}`);
        if (overlaps.length > 12) break;
      }
    }

    const corners: string[] = [];
    for (const card of root.querySelectorAll<HTMLElement>(".ant-card, .nx-glass, .ant-modal-content, .ant-drawer-content, .ant-popover-inner, .ant-dropdown-menu")) {
      if (!visible(card)) continue;
      const s = getComputedStyle(card);
      const radius = parseFloat(s.borderTopLeftRadius);
      if (!(radius >= 10)) continue;
      const r = card.getBoundingClientRect();
      if (r.top < 0 || r.bottom > window.innerHeight || r.left < 0 || r.right > window.innerWidth) continue;
      const inset = 1.5;
      for (const [x, y, name] of [
        [r.left + inset, r.top + inset, "top-left"],
        [r.right - inset, r.top + inset, "top-right"],
        [r.left + inset, r.bottom - inset, "bottom-left"],
        [r.right - inset, r.bottom - inset, "bottom-right"],
      ] as const) {
        const hit = document.elementFromPoint(x, y) as HTMLElement | null;
        if (!hit || hit === card || !card.contains(hit)) continue;
        const hs = getComputedStyle(hit);
        const bg = hs.backgroundColor;
        const painted = (bg && !/rgba\(\d+, \d+, \d+, 0\)|transparent/.test(bg)) || hs.backgroundImage !== "none";
        if (!painted) continue;
        corners.push(`${describe(card)} ${name}: ${describe(hit)} paints a square corner`);
        break;
      }
    }

    // Content running out of the bottom of its card: a card or glass panel
    // that does not clip (overflow visible) and is shorter than what it holds
    // draws its rows on the bare background below it — the jobs list ended
    // its glass after ten rows at 2560×907. Only content in the normal flow
    // counts (a badge or a popup positioned outside is a decision), and a
    // descendant that scrolls is measured by its own box, not its content.
    const spills: string[] = [];
    const CARDS = ".ant-card, .nx-glass, .nu-pane, .nx-ad-panel, .ant-modal-content, .ant-drawer-content";
    for (const card of root.querySelectorAll<HTMLElement>(CARDS)) {
      if (!visible(card)) continue;
      const cs = getComputedStyle(card);
      if (cs.overflowY !== "visible") continue;
      const bottom = card.getBoundingClientRect().bottom;
      let worst: { el: Element; by: number } | null = null;
      const walk = (el: Element) => {
        for (const child of el.children) {
          const s = getComputedStyle(child);
          if (s.display === "none" || s.position === "absolute" || s.position === "fixed") continue;
          const r = child.getBoundingClientRect();
          if (r.height > 0 && r.bottom - bottom > 4 && (!worst || r.bottom - bottom > worst.by)) worst = { el: child, by: r.bottom - bottom };
          if (s.overflowY === "visible" && s.overflowX === "visible") walk(child);
        }
      };
      walk(card);
      if (worst) {
        const found = worst as { el: Element; by: number };
        spills.push(`${describe(card).slice(0, 60)} ends ${Math.round(found.by)}px above its content (${describe(found.el).slice(0, 60)})`);
      }
      if (spills.length > 12) break;
    }

    const w = window as unknown as { __cls?: number; __shifts?: string[] };
    return {
      horizontalOverflow,
      clipped: [...new Set(clipped)].slice(0, 20),
      small: [...new Set(small)].slice(0, 30),
      overlaps,
      corners: [...new Set(corners)],
      spills: [...new Set(spills)],
      cls: Math.round((w.__cls ?? 0) * 1000) / 1000,
      shifts: (w.__shifts ?? []).slice(0, 8),
    };
  }, [scope, includeFloating] as const);
}
