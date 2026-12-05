/**
 * What the component documentation documents, and in what order (§60).
 *
 * The *demos* are files (see `sources.ts`), so their code cannot drift from
 * what they show. What is written here is the prose around them — the purpose,
 * when to reach for it, and the props — and the props are checked against the
 * component's own source by `registry.test.ts`, so a renamed prop fails a test
 * rather than leaving a table that lies.
 */

import { FRAMEWORK_ENTRIES } from "./frameworkRegistry";
import { foundationsEntries } from "@/pages/showcase/docs/entries/foundations";
import { dataDisplayEntries } from "@/pages/showcase/docs/entries/dataDisplay";
import { dataEntryEntries } from "@/pages/showcase/docs/entries/dataEntry";
import { feedbackEntries } from "@/pages/showcase/docs/entries/feedback";
import { overlaysEntries } from "@/pages/showcase/docs/entries/overlays";
import { patternsEntries } from "@/pages/showcase/docs/entries/patterns";

export type DocGroup =
  | "Foundations"
  | "Layout"
  | "Navigation"
  | "Data display"
  | "Data entry"
  | "Feedback"
  | "Charts"
  | "Overlays"
  | "Nucleus patterns"
  | "Framework";

export const GROUPS: DocGroup[] = [
  "Foundations",
  "Layout",
  "Navigation",
  "Data display",
  "Data entry",
  "Feedback",
  "Charts",
  "Overlays",
  "Nucleus patterns",
  "Framework",
];

export interface PropDoc {
  name: string;
  type: string;
  default?: string;
  description: string;
}

export interface DocEntry {
  id: string;
  name: string;
  group: DocGroup;
  /** One line: what it is for. */
  purpose: string;
  /** When to reach for it — and, where it matters, when not to. */
  when: string[];
  /** Demo file names in `./demos`, without `.tsx`. */
  demos: { id: string; title: string; note?: string }[];
  /** How to bring it in. */
  importLine: string;
  api?: PropDoc[];
  /** The shared component file this documents, for the coverage count and the props check. */
  component?: string;
}

export const ENTRIES: DocEntry[] = [
  ...foundationsEntries,
  ...dataDisplayEntries,
  ...dataEntryEntries,
  ...feedbackEntries,
  ...overlaysEntries,
  ...patternsEntries,
  ...FRAMEWORK_ENTRIES,
];

/** The shared components this documentation demonstrates, for the coverage count. */
export const DOCUMENTED_COMPONENTS: string[] = ENTRIES.flatMap((entry) => (entry.component ? [entry.component] : []));

/** Lower-case words an entry can be found by. */
export function searchText(entry: DocEntry): string {
  return [entry.name, entry.group, entry.purpose, ...entry.when, ...entry.demos.map((demo) => demo.title)]
    .join(" ")
    .toLowerCase();
}
