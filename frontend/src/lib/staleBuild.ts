/**
 * Recovering from a redeploy under an open tab.
 *
 * Pages are lazy chunks with hashed names, and a new build replaces them. A
 * tab opened before the deploy still runs the old `index` and asks for the
 * old chunk names on its next page change — nginx answers 404, the import
 * rejects, and without this the reader saw "Something broke on this page"
 * for what is really "there is a newer version". So a failed chunk reload
 * loads the page again, once: `index.html` is never cached, so the reload
 * arrives on the new build. A second failure within a minute is a real fault
 * (the chunk is genuinely missing, or the network is down) and is left to
 * the error page rather than looping.
 */

const KEY = "nu_stale_build_reload";
const WINDOW_MS = 60_000;

/** Set once this page has asked to reload: React may report the same error twice before it does. */
let reloading = false;

const PATTERNS = [
  /Failed to fetch dynamically imported module/i,
  /error loading dynamically imported module/i,
  /Importing a module script failed/i,
  /Unable to preload CSS/i,
  /Loading (CSS )?chunk [\w-]+ failed/i,
  /ChunkLoadError/i,
];

export function isStaleChunkError(error: unknown): boolean {
  const message = error instanceof Error ? `${error.name}: ${error.message}` : typeof error === "string" ? error : "";
  return PATTERNS.some((p) => p.test(message));
}

/** Reload into the new build, unless this tab already tried in the last minute. Returns whether it reloads. */
export function reloadForNewBuild(reload: () => void = () => window.location.reload()): boolean {
  if (reloading) return true;
  try {
    const last = Number(window.sessionStorage.getItem(KEY) ?? 0);
    if (Date.now() - last < WINDOW_MS) return false;
    window.sessionStorage.setItem(KEY, String(Date.now()));
  } catch {
    return false; // no sessionStorage: no loop guard, so no automatic reload
  }
  reloading = true;
  reload();
  return true;
}

/** For tests: forget that this page already asked to reload. */
export function resetStaleBuildState(): void {
  reloading = false;
}

/** Vite's own signal for a failed preload — handled before React ever sees the error. */
export function installStaleBuildRecovery(): () => void {
  const onPreloadError = (event: Event) => {
    if (reloadForNewBuild()) event.preventDefault();
  };
  window.addEventListener("vite:preloadError", onPreloadError);
  return () => window.removeEventListener("vite:preloadError", onPreloadError);
}
