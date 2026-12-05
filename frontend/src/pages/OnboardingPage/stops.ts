import { NAV_ITEMS } from "@/app/navigation";
import { tourFor } from "@/app/tours";
import { flagForPath, navItemFlag, type FeatureKey } from "@/settings/features";

/**
 * The guided tour of Nucleus on /onboarding: the parts worth a stop, in the
 * order a newcomer gets the most from them.
 *
 * A stop names its page and says why it is worth opening; what it may be
 * opened by is *not* written here. It is read from the navigation entry for
 * the page — its permission and its feature flag — so the guide can never
 * offer a page the shell would refuse, and a stop whose page the reader
 * cannot open is left out rather than leading to a "forbidden" screen.
 */
export interface GuideStop {
  key: string;
  /** The heading on the rail: a few words. */
  title: string;
  /** Which part of the product, for the eyebrow. */
  area: string;
  /** Where it is. */
  to: string;
  /** Why it is worth a look: one or two sentences. */
  why: string;
  /** What to try there, as short imperatives. */
  tryThis: string[];
  /** Draw an example assistant answer beside the text. */
  preview?: "ai-answer";
  /** A stop with no page of its own — the palette — and what it does instead. */
  action?: "palette";
}

export const GUIDE_STOPS: GuideStop[] = [
  {
    key: "assistant",
    title: "Ask the assistant",
    area: "AI",
    to: "/assistant",
    why: "Ask about your data in plain words. Answers come back as rich blocks — KPI rows, charts, tables and maps drawn from the records you may see, not prose about them.",
    tryThis: ["Ask “How did orders do this quarter by channel?”", "Ask for places — “our offices in Europe” — to get photo cards and a map", "Click a follow-up chip to keep going"],
    preview: "ai-answer",
  },
  {
    key: "documents",
    title: "Ask your documents",
    area: "AI",
    to: "/ai/documents",
    why: "Questions answered from the files in a collection, with every claim linked to the passage it came from — so you can check it rather than trust it.",
    tryThis: ["Pick a collection, ask a question", "Open a citation to see the passage in its file"],
  },
  {
    key: "explore",
    title: "Data Explorer and rules",
    area: "Find",
    to: "/explore",
    why: "One place to search every dataset. Build an advanced search out of rules — AND/OR groups over any field — then save it, share it or turn it into a chart.",
    tryThis: ["Add a rule, then a group with OR", "Save the search and find it again in the palette", "Export what matched"],
  },
  {
    key: "analytics",
    title: "Analytics",
    area: "Analyse",
    to: "/analytics",
    why: "Trends, breakdowns and comparisons across a dataset, with the period and the filters in the address so a view can be shared as a link.",
    tryThis: ["Switch the period", "Break a measure down by a field", "Copy the address and open it in another tab"],
  },
  {
    key: "insights",
    title: "Insights",
    area: "AI",
    to: "/ai/insights",
    why: "Generated analyses of a dataset — what changed, what stands out and why — each one a page of charts you can save, schedule or put on a dashboard.",
    tryThis: ["Run a suggested insight", "Save one you want to keep"],
  },
  {
    key: "dashboards",
    title: "Build a dashboard",
    area: "Overview",
    to: "/dashboards",
    why: "Your own dashboards: add widgets — numbers, charts, lists, a map — drag them into place, resize them, and choose who else sees the board.",
    tryThis: ["Create a dashboard", "Add a widget and drag its corner to resize it", "Share it with a group"],
  },
  {
    key: "tasks",
    title: "Tasks and boards",
    area: "Work",
    to: "/tasks",
    why: "Work items with owners, due dates and SLAs, as a queue, a kanban board, sprints or a timeline — the same records in each arrangement.",
    tryThis: ["Filter to what is assigned to you", "Open the kanban board and drag a card"],
  },
  {
    key: "workflows",
    title: "Automate with workflows",
    area: "Work",
    to: "/workflows",
    why: "When something happens, do something: a trigger, conditions and actions drawn on a canvas, tested against real records before it goes live.",
    tryThis: ["Open a sample workflow on its canvas", "Run a dry test"],
  },
  {
    key: "palette",
    title: "Everything from the keyboard",
    area: "Everywhere",
    to: "/home",
    why: "Ctrl K (⌘K on a Mac) opens the command palette: jump to any page, open a record by its reference, or run this page's actions without the mouse.",
    tryThis: ["Type a record reference such as TSK-00042", "Type the name of a page and press Enter"],
    action: "palette",
  },
];

/** What the navigation says a stop's page needs. */
export function requirementFor(stop: GuideStop): { permission?: string; feature?: FeatureKey } {
  const item = NAV_ITEMS.find((entry) => entry.key === stop.to);
  return { permission: item?.permission, feature: flagForPath(stop.to) ?? (item ? navItemFlag(item) : undefined) };
}

/** Whether the page has a page tour to offer. */
export const hasTour = (stop: GuideStop): boolean => !stop.action && tourFor(stop.to) !== undefined;
