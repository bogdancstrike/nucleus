/**
 * The guided tour of whichever page a reader is on (§77).
 *
 * The Help button in the header did nothing. Not "showed a link to
 * documentation" — nothing at all, which is worse than absent: a control that
 * answers no press teaches somebody that the chrome of this product is
 * decorative.
 *
 * What it does now is explain *this page*, in place, pointing at the real
 * controls. Four decisions.
 *
 * **A stop points at something on screen, by `data-testid`.** The same
 * attribute the tests address, deliberately: a tour whose targets were classes
 * or nth-children would break silently on a restyle, and one whose targets are
 * test ids breaks *a test* the moment somebody removes the control. The two
 * uses keep each other honest.
 *
 * **A stop whose target is not on the page is dropped, not centred.** Half of
 * these pages differ by role — a viewer has no "New dashboard" button — and a
 * tour that says "press the button in the corner" when there is no button in
 * the corner is worse than one that skips it (§76).
 *
 * **Every stop says *why*, not what.** "This is the filter bar" is visible
 * already. What is not visible is that the filters run in PostgreSQL rather
 * than in the browser, which is why the count is trustworthy and why it
 * survives paging — and that is the thing worth a tour.
 *
 * **The declaration lives here, not in the pages.** A page that carried its own
 * tour would be a page whose tour is only ever read by whoever edits that file;
 * one list is a list somebody can check, and `tours.test.ts` checks it against
 * the router.
 */

import { startTours } from "@/app/tourStops/start";
import { recordsTours } from "@/app/tourStops/records";
import { insightTours } from "@/app/tourStops/insight";
import { workTours } from "@/app/tourStops/work";
import { personalTours } from "@/app/tourStops/personal";
import { exchangeTours } from "@/app/tourStops/exchange";
import { operationsTours } from "@/app/tourStops/operations";
import { adminTours } from "@/app/tourStops/admin";

/** One stop: what to look at, and what is worth knowing about it. */
export interface TourStop {
  /**
   * The `data-testid` of the thing being pointed at.
   *
   * Absent means an untargeted stop, which is right exactly once per tour —
   * the opening one that describes the page as a whole.
   */
  target?: string;
  title: string;
  description: string;
}

/** Every page with something worth explaining, keyed by its route. */
export const TOURS: Record<string, TourStop[]> = {
  ...startTours,
  ...recordsTours,
  ...insightTours,
  ...workTours,
  ...personalTours,
  ...exchangeTours,
  ...operationsTours,
  ...adminTours,
};

/**
 * The tour for a path, if there is one.
 *
 * Matched on the longest declared route the path starts with, so
 * `/tasks/abc-123` gets the tasks tour and `/admin/health` is not caught by a
 * shorter `/admin`.
 */
export function tourFor(pathname: string): TourStop[] | undefined {
  let best: string | undefined;
  for (const route of Object.keys(TOURS)) {
    if (
      (pathname === route || pathname.startsWith(`${route}/`)) &&
      (!best || route.length > best.length)
    ) {
      best = route;
    }
  }
  return best ? TOURS[best] : undefined;
}
