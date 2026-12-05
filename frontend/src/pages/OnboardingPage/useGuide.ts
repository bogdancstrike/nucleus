import { useCallback, useEffect, useMemo, useState } from "react";
import { useSearchParams } from "react-router-dom";

import { useAuth } from "@/auth/AuthProvider";
import { applyParamChanges } from "@/framework";
import { useFeatures } from "@/settings/features";

import { GUIDE_STOPS, requirementFor, type GuideStop } from "./stops";

const storageKey = (userId: string | undefined) => `nucleus.guide.${userId ?? "anonymous"}`;

function readSeen(key: string): string[] {
  try {
    const parsed: unknown = JSON.parse(window.localStorage.getItem(key) ?? "[]");
    return Array.isArray(parsed) ? parsed.filter((value): value is string => typeof value === "string") : [];
  } catch {
    // A corrupt entry is a fresh start, not a broken page.
    return [];
  }
}

/**
 * The guided tour's state.
 *
 * - **Which stops** — those whose page this reader may open (permission and
 *   feature flag, read from the navigation); the rest are counted, not shown.
 * - **Where they are** — `?stop=` in the address, pushed per stop, so the
 *   browser's Back walks back through the tour and a reload stays put.
 * - **What they have seen** — per person in localStorage, so progress
 *   survives a reload and a new tab, and the next visit resumes at the first
 *   stop not yet seen.
 */
export function useGuide(stops: readonly GuideStop[] = GUIDE_STOPS) {
  const { profile, can, loading } = useAuth();
  const features = useFeatures();
  const available = useMemo(
    () =>
      stops.filter((stop) => {
        const { permission, feature } = requirementFor(stop);
        return (!permission || can(permission)) && (!feature || features(feature));
      }),
    [stops, can, features],
  );
  const hidden = stops.length - available.length;

  const key = storageKey(profile?.user.id);
  // Progress is per person: read again when the profile (and so the key) arrives.
  const [stored, setStored] = useState(() => ({ key, seen: readSeen(key) }));
  if (stored.key !== key) setStored({ key, seen: readSeen(key) });
  const seen = stored.key === key ? stored.seen : readSeen(key);
  const setSeen = useCallback(
    (update: (before: string[]) => string[]) => setStored((state) => ({ key: state.key, seen: update(state.seen) })),
    [],
  );
  const keys = available.map((stop) => stop.key);
  const resume = available.find((stop) => !seen.includes(stop.key)) ?? available[0];
  // Written explicitly, never left to a fallback: the fallback is "the first
  // stop not yet seen", which moves as the reader goes on — an entry without
  // `?stop=` would mean a different stop each time Back reached it.
  const [params, setParams] = useSearchParams();
  const asked = params.get("stop");
  const current = asked && keys.includes(asked) ? asked : resume?.key;
  const setCurrent = useCallback(
    (next: string | null, replace = false) =>
      setParams((before) => applyParamChanges(before, { stop: next }), { replace }),
    [setParams],
  );
  // Arriving without a (known) stop pins the one shown, in place.
  useEffect(() => {
    if (!loading && current && asked !== current) setCurrent(current, true);
  }, [loading, current, asked, setCurrent]);
  const index = Math.max(0, current ? keys.indexOf(current) : 0);
  const stop = available[index];

  const markSeen = useCallback(
    (stopKey: string) =>
      setSeen((before) => {
        if (before.includes(stopKey)) return before;
        const next = [...before, stopKey];
        window.localStorage.setItem(key, JSON.stringify(next));
        return next;
      }),
    [key, setSeen],
  );
  const reset = useCallback(() => {
    window.localStorage.removeItem(key);
    setSeen(() => []);
    setCurrent(available[0]?.key ?? null);
  }, [available, key, setCurrent, setSeen]);

  const go = (to: number) => {
    const target = available[to];
    if (!target) return;
    if (stop) markSeen(stop.key);
    setCurrent(target.key);
  };

  return {
    loading,
    available,
    hidden,
    stop,
    index,
    seen: new Set(seen.filter((stopKey) => keys.includes(stopKey))),
    go,
    next: () => go(index + 1),
    previous: () => go(index - 1),
    markSeen,
    reset,
  };
}
