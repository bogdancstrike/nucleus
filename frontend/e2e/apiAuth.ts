/** Signing a persona in against Keycloak once per run, and addressing the API as that persona. */

import { request, type APIRequestContext } from "@playwright/test";
import { PERSONAS, type Persona } from "./auth";

/**
 * A signed-in API caller, for *cleanup* rather than for assertions.
 *
 * Every claim in this suite is made through the browser, because that is where
 * the product is. Cleanup is the exception. Removing a row through the UI is a
 * second flow with its own modals and its own ways to fail, and when it fails
 * it leaves the row behind — which is how twenty `Chart e2e …` reports came to
 * fill the page somebody took a screenshot of. A sweep that is one request per
 * leftover cannot be defeated by an overlay that had not finished fading.
 *
 * The realm's SPA client allows the direct grant (`keycloak/realm-template.json`),
 * so a token is one request and needs no browser at all.
 */

export const KEYCLOAK = process.env["KEYCLOAK_URL"] ?? "http://localhost:8080";

export const API = process.env["API_URL"] ?? "http://localhost:5101/platform/api";

/**
 * Tokens, cached per persona for the life of the worker.
 *
 * Not an optimisation. The realm ships with `bruteForceProtected` enabled —
 * which is the right default and the reason `auth.ts` signs each persona in
 * once and replays the cookies — and an `afterEach` that asks Keycloak for a
 * fresh token on every test in three spec files asks for a few hundred of
 * them. Keycloak starts treating that as a quick-login attack, tokens come
 * back slowly or not at all, and the failures land on whichever spec happened
 * to be running: a rotating set of "product bugs" that are nothing of the
 * kind.
 *
 * A token lasts minutes and the suite runs in minutes, so one per persona per
 * worker is enough. If one does expire mid-run the sweep's own error says so
 * loudly rather than silently deleting nothing.
 */
export const tokens = new Map<Persona, Promise<string>>();

/**
 * Keep the token a signed-in browser is using, so nothing here has to ask
 * Keycloak for one.
 *
 * Called from `signIn`, which sees it on every request the app makes. This is
 * what took the direct grant off the hot path entirely: with three workers and
 * several specs sweeping, even one grant per worker per persona was enough to
 * trip the realm's brute-force protection and start returning 401 — and the
 * failure landed on whichever test was running, never on the sweep that
 * caused it.
 */
export function rememberToken(persona: Persona, token: string): void {
  tokens.set(persona, Promise.resolve(token));
}

/**
 * A bearer token for one of the seeded personas.
 *
 * The browser's, when a `signIn` has happened in this worker; otherwise a
 * direct grant, which the realm allows for the SPA client and which is the
 * only option for a sweep that runs before anything has signed in.
 */
export function tokenFor(persona: Persona): Promise<string> {
  const cached = tokens.get(persona);
  if (cached) return cached;
  const fresh = requestToken(persona);
  tokens.set(persona, fresh);
  // A failed request must not be cached, or every later sweep inherits it.
  void fresh.catch(() => tokens.delete(persona));
  return fresh;
}

export async function requestToken(persona: Persona): Promise<string> {
  const account = PERSONAS[persona];
  const context = await request.newContext();
  try {
    const response = await context.post(
      `${KEYCLOAK}/realms/template/protocol/openid-connect/token`,
      {
        form: {
          client_id: "template-spa",
          grant_type: "password",
          username: account.username,
          password: account.password,
        },
      },
    );
    if (!response.ok()) {
      throw new Error(`Keycloak refused the direct grant: ${response.status()}`);
    }
    return ((await response.json()) as { access_token: string }).access_token;
  } finally {
    await context.dispose();
  }
}

/**
 * An API context that carries `persona`'s token on every request.
 *
 * No `baseURL`: Playwright resolves a request path against it with `new URL`,
 * so a leading slash replaces the whole path and `/reports` against
 * `…/platform/api` asks for `…/reports`. That 404s, and a sweep whose list
 * request quietly fails is a sweep that deletes nothing — which is the exact
 * failure this file exists to prevent. Callers use `endpoint()` instead.
 */
export async function apiAs(persona: Persona = "admin"): Promise<APIRequestContext> {
  const token = await tokenFor(persona);
  return request.newContext({
    extraHTTPHeaders: { Authorization: `Bearer ${token}` },
  });
}

/** An absolute API address, so no path is resolved against anything. */
export function endpoint(path: string): string {
  return `${API}${path}`;
}

/**
 * An address under the *namespace* rather than under `/api`.
 *
 * The administration and notification endpoints live at `/platform/admin/…`
 * and `/platform/notifications`, not under `/platform/api` — so they need the
 * prefix without the `/api` on the end, and computing that inline was a
 * `String.replace` in the middle of a sweep.
 */
export function namespaced(path: string): string {
  return `${API.replace(/\/api$/, "")}${path}`;
}
