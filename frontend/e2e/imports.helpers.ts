/** Helpers for `imports.spec.ts`, kept apart so the spec reads as its tests. */

import { expect } from "@playwright/test";
import { apiAs, endpoint, namespaced } from "./api";
import { type Persona } from "./auth";


export const OWNER: Persona = "manager";

/** `/imports` lives beside `/notifications`, so it takes `namespaced`. */
export function url(path = ""): string {
  return namespaced(`/imports${path}`);
}

/** A name only this suite writes, so its records can be found and removed. */
export const MARK = "E2E Import";

export function csv(rows: string[][]): string {
  return rows.map((row) => row.join(",")).join("\n") + "\n";
}

export async function begin(content: string, filename = "e2e-customers.csv") {
  const api = await apiAs(OWNER);
  const response = await api.post(url(), {
    data: { target_entity: "customer", filename, content },
  });
  expect(response.status(), await response.text()).toBe(201);
  return (await response.json()) as Record<string, unknown>;
}

export async function map(id: string, mapping: Record<string, string>) {
  const api = await apiAs(OWNER);
  const response = await api.put(url(`/${id}/mapping`), {
    data: { column_mapping: mapping },
  });
  expect(response.status(), await response.text()).toBe(200);
  return (await response.json()) as Record<string, unknown>;
}

export async function settle(id: string, timeoutMs = 20_000) {
  const api = await apiAs(OWNER);
  const deadline = Date.now() + timeoutMs;
  let last: Record<string, unknown> = {};
  while (Date.now() < deadline) {
    last = (await (await api.get(url(`/${id}`))).json()) as Record<string, unknown>;
    // Polled rather than assumed instant: under gunicorn the execute is a
    // greenlet, and asserting on the response body would be asserting on a
    // race.
    // RUNNING is the only state worth waiting out: a DRAFT is waiting for a
    // person, not for a greenlet.
    if (last["status"] !== "RUNNING") return last;
    await new Promise((resolve) => setTimeout(resolve, 300));
  }
  throw new Error(`import ${id} never settled: ${JSON.stringify(last)}`);
}

/**
 * Discard the draft and remove anything it created.
 *
 * The records go **as the administrator**, not as the importer: `records.delete`
 * is administrator-only, so a sweep running as the manager was getting a 403
 * per record and reporting nothing — seven `E2E Import …` customers had
 * accumulated before anybody looked. A cleanup that cannot delete looks exactly
 * like a clean run, which is the failure `e2e/api.ts` warns about twice.
 *
 * Unconditional, in a `finally`, so it runs whether the test passed or failed.
 */
export async function sweep(id: string): Promise<void> {
  const owner = await apiAs(OWNER);
  // Twice, because `discard` takes two presses — the staged file, then the
  // record. Pressing once left a cancelled run behind per test, which is
  // exactly the ratchet `/exports` taught this suite to look for: thirty-three
  // of them before `--check` started reporting the shape.
  await owner.delete(url(`/${id}`));
  await owner.delete(url(`/${id}`));

  // Found through the explorer's own query, so the lookup cannot disagree with
  // the list a page would draw — and by the name only this suite writes,
  // never by a wider prefix.
  const admin = await apiAs("admin");
  const found = await admin.post(endpoint("/explorer/query"), {
    data: {
      resource_type: "customer",
      query_text: MARK,
      columns: ["name"],
      page_size: 100,
    },
  });
  if (!found.ok()) {
    throw new Error(`Could not list the imported records to sweep: ${found.status()}`);
  }
  const { items } = (await found.json()) as { items: { id: string; name: string }[] };
  for (const row of items) {
    if (!row.name.startsWith(MARK)) continue;
    const gone = await admin.delete(endpoint(`/records/customer/${row.id}`));
    if (!gone.ok()) {
      throw new Error(`Could not remove ${row.name}: ${gone.status()} ${await gone.text()}`);
    }
  }
}
