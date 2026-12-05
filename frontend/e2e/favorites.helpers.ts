/** Helpers for `favorites.spec.ts`, kept apart so the spec reads as its tests. */

import { apiAs, namespaced } from "./api";
import { type Persona } from "./auth";


export const OWNER: Persona = "analyst";

/** `/favorites` and `/recents` live beside `/notifications`. */
export function favorites(path = ""): string {
  return namespaced(`/favorites${path}`);
}

export function recents(path = ""): string {
  return namespaced(`/recents${path}`);
}

/** A label only this suite writes, so its rows can be found and removed. */
export const MARK = "E2E Favourite";

export async function mine() {
  const api = await apiAs(OWNER);
  return (await (await api.get(favorites())).json()) as {
    items: Array<Record<string, unknown>>;
    total: number;
    kinds: Array<{ key: string; count: number }>;
  };
}

/** Remove every bookmark this suite made, whatever it pointed at. */
export async function sweep(): Promise<void> {
  const api = await apiAs(OWNER);
  const listing = await mine();
  for (const row of listing.items) {
    if (String(row["label"]).startsWith(MARK)) {
      await api.delete(favorites(`/${String(row["id"])}`));
    }
  }
}
