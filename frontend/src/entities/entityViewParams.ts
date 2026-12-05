/** A saved view as an address: which keys belong to a view, the params a view sets, whether it fits a list, and the default one. */

import type { SavedSearch } from "@/api/explorer";

/**
 * The keys that make an address a *question* rather than just a page (§46).
 *
 * `f.`-prefixed filters count too, and are matched by prefix rather than
 * listed, because which fields a dataset can be filtered by is the server's
 * declaration and not something this file gets to know.
 */
export const VIEW_KEYS: readonly string[] = ["q", "sort", "order", "page", "page_size", "view"];

/** Whether the address already says what to show. */
export function statesItsOwnView(params: URLSearchParams): boolean {
  return Array.from(params.keys()).some(
    (key) => key.startsWith("f.") || VIEW_KEYS.includes(key),
  );
}

/**
 * The address that shows what a saved search asked for.
 *
 * The whole set, not a patch: applying a saved view must not leave a filter
 * from the previous one in place, because the reader would then be looking at
 * a question nobody saved and no name describes.
 */
export function paramsForView(view: SavedSearch): URLSearchParams {
  const next = new URLSearchParams();
  if (view.query_text) next.set("q", view.query_text);
  Object.entries(view.filters).forEach(([field, value]) => {
    // Scalars only. A search saved from the Data Explorer may carry a filter
    // value of any shape, and an address holding `[object Object]` is a filter
    // that matches nothing under a name that promises rows.
    if (typeof value === "string" && value === "") return;
    if (typeof value !== "string" && typeof value !== "number" && typeof value !== "boolean") return;
    next.set(`f.${field}`, String(value));
  });
  next.set("sort", view.sort);
  next.set("order", view.order);
  next.set("page_size", String(view.page_size));
  // So the picker can say which view is on screen, and "update this view" has
  // something to update.
  next.set("view", view.id);
  return next;
}

/**
 * Whether a saved search can be shown on an entity list at all (§46).
 *
 * A nested tree of rules is expressible in the Data Explorer's builder and not
 * in a row of facet selects. Applying one as "the handful of filters it is
 * not" would show a different set of rows under its name, so a list offers it
 * as a link to `/explore` instead.
 */
export function fitsAList(view: SavedSearch): boolean {
  return !view.condition_tree || view.rule_count === 0;
}

/** The reader's own default for this dataset — never somebody else's. */
export function defaultView(views: SavedSearch[]): SavedSearch | undefined {
  // `can_edit` is the serializer's word for "you own this": a colleague's
  // shared search marked default by its author decides what *their* list opens
  // with, not everybody's.
  return views.find((view) => view.is_default && view.can_edit && fitsAList(view));
}
