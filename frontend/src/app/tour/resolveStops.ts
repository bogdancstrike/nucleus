/**
 * Which of a tour's stops can be shown, resolved when the tour starts (§77).
 *
 * A stop points at a `data-testid`. The page may not have drawn it yet when
 * somebody presses Help — a board waits for its rows, a chart for its data —
 * so the targets are waited for, briefly, rather than read once: reading them
 * when the shell rendered dropped every stop of a page that rendered later,
 * which is why the tour "worked on some pages and not others".
 */
import type { TourStop } from "../tours";

/** The element a stop points at, if it is on screen. */
export function targetOf(stop: TourStop): HTMLElement | null {
  if (!stop.target) return null;
  // The first *visible* match: a control can be rendered twice, once per
  // layout, with one of them hidden.
  for (const element of document.querySelectorAll<HTMLElement>(`[data-testid="${stop.target}"]`)) {
    const box = element.getBoundingClientRect();
    if (box.width > 0 && box.height > 0) return element;
  }
  return null;
}

/** The stops whose targets are on screen now; untargeted stops always are. */
export function availableStops(stops: TourStop[]): TourStop[] {
  return stops.filter((stop) => !stop.target || targetOf(stop) !== null);
}

/** Whether a tour has anything to point at — an opening alone is not a tour of the page. */
export function pointsAtSomething(stops: TourStop[]): boolean {
  const targeted = stops.filter((stop) => stop.target);
  return targeted.length === 0 ? stops.length > 0 : targeted.some((stop) => targetOf(stop) !== null);
}

/**
 * The stops that can be shown, once every target has appeared or `waitMs` has
 * passed, whichever is first.
 */
export async function resolveStops(stops: TourStop[], waitMs = 2000, everyMs = 100): Promise<TourStop[]> {
  const deadline = Date.now() + waitMs;
  for (;;) {
    const ready = availableStops(stops);
    if (ready.length === stops.length || Date.now() >= deadline) return ready;
    await new Promise((resolve) => setTimeout(resolve, everyMs));
  }
}
