import { NAV_ITEMS } from "@/app/navigation";
import { tourFor } from "@/app/tours";
import { flagForPath, navItemFlag, type FeatureKey } from "@/settings/features";

import type { PreviewKey } from "./examples";
import type { LivePreview } from "./previews";
import { FIND_STOPS } from "./stopsFind";
import { WORK_STOPS } from "./stopsWork";
import { ADMIN_STOPS } from "./stopsAdmin";

/**
 * The guided tour of Nucleus on /onboarding: the parts worth a stop, in the
 * order a newcomer gets the most from them.
 *
 * A stop names its page and says what it does, when to reach for it and one
 * concrete example; what it may be opened by is *not* written here. It is read
 * from the navigation entry for the page (or for `gate`, when the stop's page
 * has no entry of its own) — its permission and its feature flag — so the
 * guide can never offer a page the shell would refuse, and a stop whose page
 * the reader cannot open is left out rather than leading to a "forbidden"
 * screen.
 */
export interface GuideStop {
  key: string;
  /** The heading on the rail: a few words. */
  title: string;
  /** Which part of the product, for the eyebrow. */
  area: string;
  /** Where it is. */
  to: string;
  /** The navigation entry whose permission and flag apply, when `to` has none. */
  gate?: string;
  /** What it does: one or two sentences. */
  why: string;
  /** When to reach for it. */
  when: string;
  /** One concrete example, as a reader would meet it. */
  example: string;
  /** What to try there, as short imperatives. */
  tryThis: string[];
  /** Example assistant answers drawn beside the text, the first shown first. */
  answers?: PreviewKey[];
  /** A live, sample-data rendering of the page's key component. */
  preview?: LivePreview;
  /** A stop with no page of its own — the palette — and what it does instead. */
  action?: "palette";
}

export const GUIDE_STOPS: GuideStop[] = [...FIND_STOPS, ...WORK_STOPS, ...ADMIN_STOPS];

/** What the navigation says a stop's page needs. */
export function requirementFor(stop: GuideStop): { permission?: string; feature?: FeatureKey } {
  const path = stop.gate ?? stop.to;
  const item = NAV_ITEMS.find((entry) => entry.key === path);
  return { permission: item?.permission, feature: flagForPath(path) ?? (item ? navItemFlag(item) : undefined) };
}

/** Whether the page has a page tour to offer. */
export const hasTour = (stop: GuideStop): boolean => !stop.action && tourFor(stop.to) !== undefined;
