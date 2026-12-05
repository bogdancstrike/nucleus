/** Helpers for `exports.spec.ts`, kept apart so the spec reads as its tests. */

import { expect, request } from "@playwright/test";
import { apiAs, namespaced } from "./api";
import { type Persona } from "./auth";


/**
 * `/exports` lives beside `/notifications` rather than under `/api`, so it
 * takes `namespaced` — the same prefix the administration endpoints use.
 */
export function url(path = ""): string {
  return namespaced(`/exports${path}`);
}

/**
 * Fetch a signed URL with no credentials at all.
 *
 * Deliberately not through `apiAs`: that context carries a bearer token on
 * every request, and S3 answers a presigned URL *plus* an `Authorization`
 * header with 400 — two authentication mechanisms for one request. Which is
 * also the claim worth making, so this helper is the assertion: a signed URL
 * needs nothing but itself, which is what lets the bytes bypass the API.
 */
export async function fetchSigned(link: string) {
  const anonymous = await request.newContext();
  try {
    const response = await anonymous.get(link);
    return { status: response.status(), text: await response.text(), body: await response.body() };
  } finally {
    await anonymous.dispose();
  }
}

/** Queue an export as this persona and hand back the row. */
export async function queue(
  persona: Persona,
  body: Record<string, unknown>,
): Promise<Record<string, unknown>> {
  const api = await apiAs(persona);
  const response = await api.post(url(), { data: body });
  expect(response.status(), await response.text()).toBe(201);
  return (await response.json()) as Record<string, unknown>;
}

export async function settle(
  persona: Persona,
  id: string,
  timeoutMs = 20_000,
): Promise<Record<string, unknown>> {
  const api = await apiAs(persona);
  const deadline = Date.now() + timeoutMs;
  let last: Record<string, unknown> = {};
  while (Date.now() < deadline) {
    const response = await api.get(url(`/${id}`));
    last = (await response.json()) as Record<string, unknown>;
    // Polled rather than assumed instant: under gunicorn the work is a
    // greenlet, and a test that asserted on the response body would be
    // asserting on a race.
    if (!["QUEUED", "RUNNING", "RETRYING"].includes(String(last["status"]))) return last;
    await new Promise((resolve) => setTimeout(resolve, 400));
  }
  throw new Error(`export ${id} never finished: ${JSON.stringify(last)}`);
}

/**
 * Let an export go entirely.
 *
 * Twice, because `forget` takes two presses — the file, then the record — and
 * the same shape `sweepMailThreads` documents for threads. Pressing once left
 * a row behind per test, which is a ratchet: `/exports` filled up with every
 * run until `--check` started reporting them, which is how this was found.
 */
export async function discard(persona: Persona, id: string): Promise<void> {
  const api = await apiAs(persona);
  await api.delete(url(`/${id}`));
  await api.delete(url(`/${id}`));
}
