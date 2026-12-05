/**
 * Size an element to reach the bottom of the window, whatever sits above it.
 *
 * A page like chat is one panel that scrolls inside itself: its height is
 * "the rest of the screen", which depends on the header, the density and the
 * banner above it — so it is measured, not guessed with `calc(100dvh - Npx)`.
 * Re-measured on resize, and when anything above it changes size.
 */
import { useLayoutEffect, type RefObject } from "react";

export function useFillHeight(ref: RefObject<HTMLElement>, { gap = 18, min = 420 }: { gap?: number; min?: number } = {}): void {
  useLayoutEffect(() => {
    const element = ref.current;
    if (!element) return undefined;
    const fit = () => {
      const top = element.getBoundingClientRect().top + window.scrollY;
      element.style.height = `${Math.max(min, Math.round(window.innerHeight - top - gap))}px`;
    };
    fit();
    window.addEventListener("resize", fit);
    // Something above (a banner, a wrapped header) moving the panel down.
    const above = typeof ResizeObserver === "undefined" ? undefined : new ResizeObserver(fit);
    if (above && element.parentElement) above.observe(element.parentElement);
    return () => {
      window.removeEventListener("resize", fit);
      above?.disconnect();
    };
  }, [ref, gap, min]);
}
