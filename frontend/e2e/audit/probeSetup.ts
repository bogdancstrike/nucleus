/** Preparing a page for the sweep: viewports, the pinned theme, read-only platform calls, layout-shift watching, console collection and settling. */

import type { BrowserContext, Page } from "@playwright/test";

/**
 * The UI audit's eyes (audit A).
 *
 * Everything here measures the *rendered* page rather than the source: what a
 * reader at one width, in one appearance, would actually see. Each finding is a
 * short sentence naming the element, so a failure reads as a bug report rather
 * than a number.
 */

export type Device = "pc" | "tablet" | "phone";

export type Theme = "light" | "dark";

export const VIEWPORTS: Record<Device, { width: number; height: number }> = {
  pc: { width: 1440, height: 900 },
  tablet: { width: 1194, height: 834 },
  phone: { width: 390, height: 844 },
};

/**
 * Pin the appearance for this page.
 *
 * The account's saved theme wins over `localStorage` once `/me` resolves, and
 * switching it through the UI would write the shared persona's preference for
 * every other spec. Rewriting the one response is the change nobody else sees.
 */
/**
 * Writes that change the platform for everybody, answered here and never sent.
 *
 * The stack is shared and live: a crawler that flips a flag switch, saves a
 * setting or rotates a key changes it for every person signed in. These are
 * refused with a local 200 whatever the harness clicks; the audit sees the
 * page react, the platform does not.
 */
export const PLATFORM_WRITES =
  /\/platform\/api\/(settings|flags|feature-flags|roles|admin\/|sla|integrations|impersonat|onboarding\/sample|sample-data|api-clients|announcements\/[^/]+\/publish|forms\/[^/]+\/publish|jobs)/;

export async function guardPlatformWrites(context: BrowserContext): Promise<void> {
  await context.route(PLATFORM_WRITES, async (route) => {
    if (route.request().method() === "GET") return route.continue();
    return route.fulfill({ status: 200, json: {} });
  });
}

export async function pinTheme(context: BrowserContext, theme: Theme): Promise<void> {
  await guardPlatformWrites(context);
  await context.addInitScript((value) => {
    try {
      localStorage.setItem("nucleus.appearance", value);
      localStorage.setItem("nucleus.sidebar.collapsed", "false");
    } catch {
      /* private mode */
    }
  }, theme);
  // The last profile the server sent, so a write can be answered with the
  // whole thing — the app replaces its preferences with the response, and an
  // echo of only the changed key crashed it ("landing_page" of undefined).
  let profile: { preferences?: Record<string, unknown> } | null = null;
  const merge = (base: unknown, patch: unknown): unknown => {
    if (!patch || typeof patch !== "object" || Array.isArray(patch)) return patch;
    const out: Record<string, unknown> = { ...((base as Record<string, unknown>) ?? {}) };
    for (const [key, value] of Object.entries(patch)) out[key] = merge(out[key], value);
    return out;
  };
  await context.route("**/platform/api/me", async (route) => {
    const method = route.request().method();
    // The app writes the appearance it booted with back to the account. A
    // crawl must never change the shared persona, so the write is answered
    // here and goes no further.
    if (method === "PUT" || method === "PATCH") {
      const sent = (route.request().postDataJSON() ?? {}) as { preferences?: unknown; user?: unknown };
      if (profile && sent.preferences) {
        profile = { ...profile, preferences: merge(profile.preferences, sent.preferences) as Record<string, unknown> };
        return route.fulfill({ status: 200, json: { preferences: profile.preferences } });
      }
      return route.fulfill({ status: 200, json: merge(profile, sent.user ?? {}) as object });
    }
    if (method !== "GET") return route.continue();
    const response = await route.fetch();
    const body = await response.json().catch(() => null);
    if (body?.preferences?.appearance) {
      body.preferences.appearance.theme = theme;
      // Expanded, whatever the shared account says: `preferences.last.spec` folds
      // the admin's sidebar for the length of its test, and a shell test
      // running beside it started on the rail and could not find "Collapse
      // sidebar".
      body.preferences.appearance.sidebar_collapsed = false;
    }
    profile = body;
    await route.fulfill({ response, json: body });
  });
}

/** Cumulative layout shift, recorded from the first paint. */
export async function watchLayoutShift(context: BrowserContext): Promise<void> {
  await context.addInitScript(() => {
    const w = window as unknown as { __cls: number; __shifts: string[] };
    w.__cls = 0;
    w.__shifts = [];
    try {
      new PerformanceObserver((list) => {
        for (const entry of list.getEntries() as unknown as {
          value: number;
          hadRecentInput: boolean;
          sources?: { node?: Node }[];
        }[]) {
          if (entry.hadRecentInput) continue;
          w.__cls += entry.value;
          const node = entry.sources?.[0]?.node as Element | undefined;
          if (entry.value > 0.01 && node?.className !== undefined)
            w.__shifts.push(`${node.tagName?.toLowerCase()}.${String(node.className).split(" ")[0]} ${entry.value.toFixed(3)}`);
        }
      }).observe({ type: "layout-shift", buffered: true });
    } catch {
      /* unsupported */
    }
  });
}

/** Noise that is not the product: dev tooling and browser chatter. */
export const IGNORED_CONSOLE = [
  /Download the React DevTools/,
  /\[vite\]/,
  /React Router Future Flag Warning/,
  // Keycloak's silent SSO iframe probes third-party cookies on every boot.
  /3p-cookies|silent-check-sso|step2\.html/,
  /Failed to load resource: the server responded with a status of 401/,
  // A websocket reconnecting after a deploy is the live provider doing its job.
  /WebSocket connection to .* failed/,
];

export type Collector = { console: string[]; requests: string[] };

export function collect(page: Page): Collector {
  const found: Collector = { console: [], requests: [] };
  page.on("console", (message) => {
    const type = message.type();
    if (type !== "error" && type !== "warning") return;
    const text = message.text();
    if (IGNORED_CONSOLE.some((pattern) => pattern.test(text))) return;
    found.console.push(`${type}: ${text.slice(0, 300)}`);
  });
  page.on("pageerror", (error) => found.console.push(`pageerror: ${error.message.slice(0, 300)}`));
  page.on("response", (response) => {
    const status = response.status();
    const url = response.url();
    if (status < 400 || !url.includes("/platform/")) return;
    // 401 before the token refreshes is the auth handshake, not a failure.
    if (status === 401) return;
    found.requests.push(`${status} ${response.request().method()} ${url.replace(/^https?:\/\/[^/]+/, "")}`);
  });
  page.on("requestfailed", (request) => {
    const failure = request.failure()?.errorText ?? "";
    // Navigating away aborts whatever the previous page had in flight.
    if (/ERR_ABORTED|NS_BINDING_ABORTED/.test(failure)) return;
    found.requests.push(`failed ${request.method()} ${request.url().replace(/^https?:\/\/[^/]+/, "")} ${failure}`);
  });
  return found;
}

/** Wait for the page to stop moving: network quiet, animations finished. */
export async function settle(page: Page, extra = 400): Promise<void> {
  await page.waitForLoadState("networkidle", { timeout: 15_000 }).catch(() => undefined);
  await page
    .waitForFunction(
      () =>
        !document.querySelector(".ant-skeleton-active, .ant-spin-spinning") &&
        document.getAnimations().every((a) => a.playState !== "running" || (a.effect?.getTiming().iterations ?? 1) === Infinity),
      undefined,
      { timeout: 8_000 },
    )
    .catch(() => undefined);
  await page.waitForTimeout(extra);
}
