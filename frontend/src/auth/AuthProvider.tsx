import { useMutation, useQuery, useQueryClient } from "@tanstack/react-query";
import {
  createContext,
  useCallback,
  useContext,
  useEffect,
  useLayoutEffect,
  useMemo,
  useRef,
  useState,
  type ReactNode,
} from "react";
import { Spin } from "antd";

import { meApi, type CurrentUser } from "@/api/me";
import { markSignedIn } from "@/auth/keycloak";
import { sharedAppearance, useAppearance } from "@/theme/AppearanceProvider";
import { signOut } from "./keycloak";
import { queryKeys } from "@/lib/queryKeys";
import { STORAGE_KEYS } from "@/config";

/** Whether this browser has painted the app before, and so remembers a density. */
function remembersAppearance(): boolean {
  try {
    return window.localStorage.getItem(STORAGE_KEYS.density) !== null;
  } catch {
    return false;
  }
}

interface AuthContextValue {
  profile: CurrentUser | null;
  loading: boolean;
  error: Error | null;
  can: (permission?: string) => boolean;
  refresh: () => Promise<unknown>;
  signOut: () => Promise<void>;
}

const AuthContext = createContext<AuthContextValue | null>(null);

export function AuthProvider({ children }: { children: ReactNode }) {
  const queryClient = useQueryClient();
  const { appearance, density, setAppearance, setDensity } = useAppearance();
  const remoteApplied = useRef(false);
  const lastSaved = useRef({ theme: appearance, density });

  const query = useQuery({
    queryKey: queryKeys.me(),
    queryFn: ({ signal }) => meApi.get(signal),
    staleTime: 0,
  });

  const preferenceMutation = useMutation({
    mutationFn: (preferences: Parameters<typeof meApi.updatePreferences>[0]) =>
      meApi.updatePreferences(preferences),
    onSuccess: ({ preferences }) => {
      queryClient.setQueryData<CurrentUser>(queryKeys.me(), (current) =>
        current ? { ...current, preferences } : current,
      );
    },
  });

  // The credential worked end to end, so this tab is not in a sign-in loop.
  //
  // The guard in `keycloak.ts` refuses to re-authenticate twice in fifteen
  // seconds, on the grounds that the second time is a loop. Clearing the mark
  // on a *successful* profile read is what makes that precise rather than
  // merely conservative: somebody whose token expires twice in a busy minute
  // is refreshed silently both times, and only a round trip that comes back
  // still unauthorised is treated as one (§34).
  useEffect(() => {
    if (query.data) markSignedIn();
  }, [query.data]);

  // A browser that has never shown the app has no density to paint with, and
  // painting the default first rescaled the whole shell a moment later when
  // the account's own arrived — a layout shift of 0.6–0.8 on a compact account
  // (§56). So the first visit waits for the profile, which is one short
  // request; every later visit paints at once from what localStorage kept.
  const [coldStart] = useState(() => !remembersAppearance());

  // localStorage painted the first frame without a flash. Once identity
  // resolves, the user's durable server-side preference wins — applied before
  // the browser paints, so no frame shows the stale one.
  //
  // One exception: the light/dark the sign-in page showed. The reader just
  // signed in looking at it — and may have flipped it there — so the platform
  // opens the same way, and that choice is saved as the account's.
  // `mutate` is reference-stable, so this does not re-run the hydration.
  const saveAppearance = preferenceMutation.mutate;
  useLayoutEffect(() => {
    if (!query.data || remoteApplied.current) return;
    const remote = query.data.preferences.appearance;
    const chosen = sharedAppearance() ?? remote.theme;
    lastSaved.current = { theme: chosen, density: remote.density };
    setAppearance(chosen);
    if (chosen !== remote.theme) {
      saveAppearance({ appearance: { theme: chosen, density: remote.density } });
    }
    setDensity(remote.density);
    remoteApplied.current = true;
  }, [query.data, setAppearance, setDensity, saveAppearance]);

  // Persist later UI changes, but never write the hydration values back.
  //
  // Written on the spot rather than debounced: appearance and density change
  // by a discrete click, not by typing, so there is nothing to coalesce — and
  // a debounce loses the change entirely when the click is followed by a
  // reload before the timer fires, which is exactly how a user tries a theme
  // and finds it did not stick. `mutate` is reference-stable in React Query,
  // so this effect runs on a real change and not on every render.
  const persistPreferences = preferenceMutation.mutate;
  useEffect(() => {
    if (!remoteApplied.current) return;
    if (lastSaved.current.theme === appearance && lastSaved.current.density === density) return;
    lastSaved.current = { theme: appearance, density };
    persistPreferences({ appearance: { theme: appearance, density } });
  }, [appearance, density, persistPreferences]);

  const permissionSet = useMemo(
    () => new Set(query.data?.permissions ?? []),
    [query.data?.permissions],
  );
  const can = useCallback(
    (permission?: string) => !permission || permissionSet.has(permission),
    [permissionSet],
  );

  const value = useMemo<AuthContextValue>(
    () => ({
      profile: query.data ?? null,
      loading: query.isLoading,
      error: query.error instanceof Error ? query.error : null,
      can,
      refresh: query.refetch,
      signOut,
    }),
    [query.data, query.isLoading, query.error, query.refetch, can],
  );

  if (coldStart && query.isLoading) {
    return (
      <div className="nu-boot" role="status" aria-live="polite">
        <Spin size="large" />
        <span>Signing you in…</span>
      </div>
    );
  }

  return <AuthContext.Provider value={value}>{children}</AuthContext.Provider>;
}

export function useAuth(): AuthContextValue {
  const value = useContext(AuthContext);
  if (!value) throw new Error("useAuth must be used inside <AuthProvider>");
  return value;
}

/**
 * The auth context, or null outside an `AuthProvider` — for readers that have
 * a sensible answer without one (feature flags read as ungated, §27).
 */
export function useOptionalAuth(): AuthContextValue | null {
  return useContext(AuthContext);
}

export function usePermission(permission: string): boolean {
  return useAuth().can(permission);
}
