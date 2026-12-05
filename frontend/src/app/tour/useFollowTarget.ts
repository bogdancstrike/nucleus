import { useEffect } from "react";

/**
 * Keep AntD's spotlight on its target while the tour is open.
 *
 * The Tour measures its target once per step and again only on a window
 * `resize`. The shell scrolls inside `#nu-main`, not the window, and pages
 * keep settling after a step opens (a chart sizing itself, a list arriving),
 * so the hole was left where the target *had been* — 36px off on the
 * showcase. Any scroll, any change of the page's size, and a few moments after
 * each step opens are passed on as a `resize`, once per frame at most.
 */
/**
 * A pinned panel (no room beside a large target) goes to the half of the
 * screen the spotlight is *not* in. Read from the hole AntD cut, which is
 * where the target is now; written on `<html>` because AntD rewrites the
 * popup's own class on every render.
 */
export function pinAwayFromHole(): void {
  const svg = document.querySelector<SVGSVGElement>(".nx-ov-tour.ant-tour-mask svg");
  const hole = svg?.querySelector("mask rect:not(:first-child)");
  const root = document.documentElement;
  if (!svg || !hole) {
    delete root.dataset["nuTourPin"];
    return;
  }
  const centre = Number(hole.getAttribute("y")) + Number(hole.getAttribute("height")) / 2;
  const height = svg.getBoundingClientRect().height || window.innerHeight;
  root.dataset["nuTourPin"] = centre > height / 2 ? "top" : "bottom";
}

export function useFollowTarget(open: boolean, step: number): void {
  useEffect(() => {
    if (!open) return undefined;
    let frame = 0;
    const nudge = () => {
      if (frame) return;
      frame = requestAnimationFrame(() => {
        window.dispatchEvent(new Event("resize"));
        frame = requestAnimationFrame(() => {
          frame = 0;
          pinAwayFromHole();
        });
      });
    };
    document.addEventListener("scroll", nudge, { capture: true, passive: true });
    const observer = typeof ResizeObserver === "undefined" ? null : new ResizeObserver(nudge);
    observer?.observe(document.body);
    const timers = [120, 400, 900].map((ms) => window.setTimeout(nudge, ms));
    return () => {
      document.removeEventListener("scroll", nudge, { capture: true });
      observer?.disconnect();
      timers.forEach((timer) => window.clearTimeout(timer));
      cancelAnimationFrame(frame);
      delete document.documentElement.dataset["nuTourPin"];
    };
  }, [open, step]);
}
