import { type GlobalHit } from "@/api/search";
import { RECORD_PAGES } from "@/app/records";

//: Two letters before the server is asked. One matches most of a database,
//: and the answer would be discarded by the next keystroke.
export const MIN_RECORD_TERM = 2;

/**
 * Where selecting a record goes.
 *
 * Its own page when this dataset has one, and the explorer narrowed to it when
 * it does not — `/files` and `/admin/users` list records the router serves no
 * detail route for, and sending somebody to a 404 is worse than sending them
 * to a filtered list.
 */
export function recordAddress(hit: GlobalHit, path: string): string {
  if (RECORD_PAGES.has(hit.resource_type)) return `${path}/${hit.id}`;
  return `/explore?resource=${hit.resource_type}&f.id=${hit.id}`;
}

export const isMacPlatform =
  typeof navigator !== "undefined" && /Mac|iPhone|iPad/.test(navigator.platform);

/** The palette's groups, in the order they are always drawn. */
export const GROUP_ORDER = ["page", "general", "records", "views", "settings"] as const;
export type GroupKey = (typeof GROUP_ORDER)[number];

/** One row the palette can show. `value` is what it is scored by, and unique. */
export interface PaletteEntry<Extra = unknown> {
  value: string;
  group: GroupKey;
  extra: Extra;
}

export interface Ranked<Extra> {
  /** The single best match, drawn first and nowhere else; none while nothing is typed. */
  best: PaletteEntry<Extra> | null;
  /** Every group in `GROUP_ORDER`, its matching rows best first. Empty groups are kept, empty. */
  groups: { key: GroupKey; entries: PaletteEntry<Extra>[] }[];
}

/**
 * What the palette shows for a query, scored and ordered here rather than by
 * cmdk.
 *
 * Three decisions, each answering a way the old palette misbehaved.
 *
 * **The groups never change places.** Re-sorting groups on every keystroke
 * made the list jump under the reader as they typed. The order is fixed; only
 * the rows inside a group are sorted, best first.
 *
 * **The best match is its own row, at the top.** That is what Enter runs, so
 * "tickets" on the dashboard opens Tickets rather than whichever group happened
 * to come first — and it is not repeated lower down, so nothing is listed twice.
 *
 * **A record from the server is the best match only when nothing local is.**
 * Records arrive a beat after the keystroke; letting them take the top row
 * would swap what Enter does while somebody is reaching for it.
 */
export function rankEntries<Extra>(
  entries: PaletteEntry<Extra>[],
  query: string,
  score: (value: string, search: string) => number,
): Ranked<Extra> {
  const seen = new Set<string>();
  const unique = entries.filter((entry) => (seen.has(entry.value) ? false : (seen.add(entry.value), true)));
  const search = query.trim();
  if (!search) {
    return { best: null, groups: GROUP_ORDER.map((key) => ({ key, entries: unique.filter((entry) => entry.group === key) })) };
  }
  const scored = unique
    .map((entry, index) => ({ entry, index, score: score(entry.value, search) }))
    .filter((item) => item.score > 0);
  const top = (pool: typeof scored) =>
    pool.reduce<(typeof scored)[number] | null>((winner, item) => (!winner || item.score > winner.score ? item : winner), null);
  const best = top(scored.filter((item) => item.entry.group !== "records")) ?? top(scored);
  return {
    best: best?.entry ?? null,
    groups: GROUP_ORDER.map((key) => ({
      key,
      entries: scored
        .filter((item) => item.entry.group === key && item.entry !== best?.entry)
        .sort((a, b) => b.score - a.score || a.index - b.index)
        .map((item) => item.entry),
    })),
  };
}

/** The value the highlight should rest on: the best match, or the first row. */
export function firstValue<Extra>(ranked: Ranked<Extra>): string {
  return ranked.best?.value ?? ranked.groups.find((group) => group.entries.length > 0)?.entries[0]?.value ?? "";
}
