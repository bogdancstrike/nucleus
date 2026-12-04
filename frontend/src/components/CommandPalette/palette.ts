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

/** One group of the palette, with the values cmdk will score its items by. */
export interface PaletteGroup<Node> {
  key: string;
  values: string[];
  node: Node;
}

/**
 * The groups, best match first.
 *
 * cmdk 1.1 means to do this itself and cannot: it finds each group by
 * `[data-value="<encoded React id>"]` while the attribute holds the group's
 * value, so no group ever moves. The page's own commands then sat on top
 * whatever was typed, and Enter ran the weakest fuzzy match in the list —
 * "tickets" on the dashboard opened Analytics. With nothing typed the order
 * is the declared one, page commands first; the sort is stable, so equal
 * scores keep it too.
 */
export function orderGroups<Node>(
  groups: PaletteGroup<Node>[],
  query: string,
  score: (value: string, search: string) => number,
): PaletteGroup<Node>[] {
  const search = query.trim();
  if (!search) return groups;
  const best = new Map(
    groups.map((group) => [group.key, Math.max(0, ...group.values.map((value) => score(value, search)))]),
  );
  return [...groups].sort((a, b) => best.get(b.key)! - best.get(a.key)!);
}
