import { useCallback } from "react";
import { useSearchParams } from "react-router-dom";

import { applyParamChanges, type ParamChanges } from "@/hooks/useUrlState";

export { applyParamChanges, useUrlState, type ParamChanges } from "@/hooks/useUrlState";
export { useUrlOverlay } from "@/hooks/useUrlOverlay";

export interface UrlParamOptions<V extends string> {
  /** The value when the address has none; writing it removes the key, so the default leaves a clean address. */
  fallback: V;
  /** The only values accepted; anything else in the address reads as `fallback`. */
  allowed?: readonly V[];
  /**
   * A *place* — a tab, an open record — pushes a history entry so back returns
   * to it. Anything else (a filter, a sort) replaces the current one.
   */
  place?: boolean;
}

/**
 * One value kept in the address: a tab, a filter, a view.
 *
 * ```tsx
 * const [tab, setTab] = useUrlParam("tab", { fallback: "overview", allowed: ["overview", "history"], place: true });
 * ```
 *
 * The address is the state: a reload, a pasted link and the back button all
 * land on what the reader was looking at. Other parameters are left alone.
 */
export function useUrlParam<V extends string>(key: string, { fallback, allowed, place = false }: UrlParamOptions<V>): [V, (next: V | null) => void] {
  const [params, setParams] = useSearchParams();
  const raw = params.get(key);
  const value = raw !== null && (!allowed || (allowed as readonly string[]).includes(raw)) ? (raw as V) : fallback;
  const set = useCallback(
    (next: V | null) =>
      setParams((current) => applyParamChanges(current, { [key]: next === fallback ? null : next }), {
        replace: !place || next === null,
      }),
    [fallback, key, place, setParams],
  );
  return [value, set];
}

/** Several keys at once, replacing — for a filter bar's "Clear all". */
export function useUrlParams(): { params: URLSearchParams; set: (changes: ParamChanges) => void } {
  const [params, setParams] = useSearchParams();
  const set = useCallback((changes: ParamChanges) => setParams((current) => applyParamChanges(current, changes), { replace: true }), [setParams]);
  return { params, set };
}
