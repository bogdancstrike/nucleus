/** Writing and sweeping a test's own announcements, dashboards, saved searches, reports and folders. */

import { apiAs, endpoint } from "./apiAuth";
import { type Persona } from "./auth";

/** Change a board — used to share one so a colleague can try to read it. */
export async function updateBoard(
  id: string,
  input: Record<string, unknown>,
  persona: Persona = "admin",
): Promise<void> {
  const api = await apiAs(persona);
  try {
    const response = await api.put(endpoint(`/kanban/boards/${id}`), { data: input });
    if (!response.ok()) {
      throw new Error(`Could not update the board: ${response.status()} ${await response.text()}`);
    }
  } finally {
    await api.dispose();
  }
}

/**
 * Publish a notice, and hand back its id.
 *
 * Written through the API rather than through the drawer because these tests
 * are about what the *reader* sees: driving an author's form first would make
 * every one of them a test of the form as well, and a failure there would read
 * as a failure of the noticeboard.
 *
 * Not `page.evaluate(fetch(...))`, which was the first attempt: the SPA holds
 * its bearer token in memory and adds the header itself, so a bare `fetch`
 * from the page is unauthenticated — and in an `afterEach` the page may
 * already be on `about:blank`, where a relative URL cannot even be parsed.
 */
export async function writeAnnouncement(
  notice: Record<string, unknown>,
  persona: Persona = "admin",
): Promise<string> {
  const api = await apiAs(persona);
  try {
    const response = await api.post(endpoint("/announcements"), {
      data: {
        body: "Written by the end-to-end suite.",
        category: "NEWS",
        severity: "INFO",
        status: "PUBLISHED",
        publish_at: new Date(Date.now() - 60_000).toISOString(),
        ...notice,
      },
    });
    if (!response.ok()) {
      throw new Error(`Could not write the notice: ${response.status()} ${await response.text()}`);
    }
    return ((await response.json()) as { id: string }).id;
  } finally {
    await api.dispose();
  }
}

/**
 * Delete these notices, by id.
 *
 * By id and not by title prefix, which was the first version: these tests run
 * in parallel and a prefix sweep in one test's `afterEach` deleted a sibling's
 * notice while it was still reading it — the board then showed nothing and the
 * failure read as "acknowledging did not survive a reload". The same mistake
 * `sweepSavedSearches` documents, made twice.
 */
export async function sweepAnnouncements(
  ids: string[],
  persona: Persona = "admin",
): Promise<void> {
  if (ids.length === 0) return;
  const api = await apiAs(persona);
  try {
    for (const id of ids) {
      await api.delete(endpoint(`/announcements/${id}`));
    }
  } finally {
    await api.dispose();
  }
}

/**
 * Delete every dashboard whose name starts with one of `prefixes`.
 *
 * Through the API for the same reason reports are, plus one of its own: the
 * UI sweep this replaced clicked a Delete button and then waited on a
 * confirmation modal, and under the full suite's load that wait expired often
 * enough to fail tests that had already passed. Cleanup that can fail a
 * passing test has its purpose inverted.
 */
export async function sweepDashboards(
  prefixes: string[],
  persona: Persona = "admin",
): Promise<void> {
  const api = await apiAs(persona);
  try {
    const response = await api.get(endpoint("/dashboards"), { params: { page_size: 200 } });
    if (!response.ok()) {
      throw new Error(`Could not list dashboards to sweep: ${response.status()}`);
    }
    const { items } = (await response.json()) as { items: { id: string; name: string }[] };
    for (const board of items) {
      if (!prefixes.some((prefix) => board.name.startsWith(prefix))) continue;
      await api.delete(endpoint(`/dashboards/${board.id}`));
    }
  } finally {
    await api.dispose();
  }
}

/**
 * Delete every saved search whose name starts with one of `prefixes`.
 *
 * This file had no sweep, and it showed: leftovers from failed runs piled up
 * on the panel until one whose random suffix happened to contain the letters
 * "ok" made `getByRole("button", {name: "OK"})` match five elements. Playwright
 * matches an accessible name by substring unless told otherwise — so the
 * locator was wrong too — but a panel that fills up with a previous run's rows
 * will find the next such coincidence on its own.
 */
export async function sweepSavedSearches(
  names: string[],
  persona: Persona = "admin",
): Promise<void> {
  if (names.length === 0) return;
  const wanted = new Set(names);
  const api = await apiAs(persona);
  try {
    const response = await api.get(endpoint("/saved-searches"), { params: { page_size: 200 } });
    if (!response.ok()) {
      throw new Error(`Could not list saved searches to sweep: ${response.status()}`);
    }
    const { items } = (await response.json()) as { items: { id: string; name: string }[] };
    for (const search of items) {
      // Exact names, not a prefix. These tests run in parallel, and a sweep
      // that deleted every "E2E search …" row deleted the *sibling* test's
      // fixture while it was still using it — the explorer then showed every
      // record and the failure read as "the saved search did not restore its
      // question", which is a product bug it never had.
      if (!wanted.has(search.name)) continue;
      await api.delete(endpoint(`/saved-searches/${search.id}`));
    }
  } finally {
    await api.dispose();
  }
}

/**
 * Delete every saved report whose name starts with one of `prefixes`.
 *
 * Unconditional by design: called from `afterEach`, it runs whether the test
 * passed, failed or timed out, which is the only version of cleanup that keeps
 * a shared database usable. Reports created by a *different* persona are left
 * alone — a sweep that could delete a colleague's row would be a worse problem
 * than the one it solves.
 */
export async function sweepReports(prefixes: string[], persona: Persona = "admin"): Promise<void> {
  const api = await apiAs(persona);
  try {
    const response = await api.get(endpoint("/reports"), { params: { page_size: 200 } });
    // Loud rather than silent: a sweep that cannot list is a sweep that
    // deletes nothing, and it would look exactly like a clean run.
    if (!response.ok()) {
      throw new Error(`Could not list reports to sweep: ${response.status()}`);
    }
    const { items } = (await response.json()) as { items: { id: string; name: string }[] };
    for (const report of items) {
      if (!prefixes.some((prefix) => report.name.startsWith(prefix))) continue;
      await api.delete(endpoint(`/reports/${report.id}`));
    }
  } finally {
    await api.dispose();
  }
}

/**
 * Save a search through the API, and hand back its id (§5, §46).
 *
 * For the one claim that needs a saved search a *list* cannot build: a
 * condition tree. Driving the Data Explorer's rule builder first would make
 * that test a test of the builder as well, and a failure there would read as a
 * failure of the list's views menu. The builder has its own spec.
 */
export async function writeSavedSearch(
  search: Record<string, unknown>,
  persona: Persona = "admin",
): Promise<string> {
  const api = await apiAs(persona);
  try {
    const response = await api.post(endpoint("/saved-searches"), {
      data: {
        resource_type: "task",
        scope: "PRIVATE",
        sort: "updated_at",
        order: "desc",
        columns: ["reference", "title", "status"],
        page_size: 25,
        view_mode: "table",
        ...search,
      },
    });
    if (!response.ok()) {
      throw new Error(
        `Could not save the search: ${response.status()} ${await response.text()}`,
      );
    }
    return ((await response.json()) as { id: string }).id;
  } finally {
    await api.dispose();
  }
}

/**
 * Delete every file folder whose name starts with one of `prefixes`.
 *
 * The library's own cleanup sweeps *files*; a folder is a separate row and
 * would otherwise pile up in the tree one run at a time, which is how the
 * dashboards gallery came to hold forty-four leftovers.
 */
export async function sweepFolders(
  prefixes: string[],
  persona: Persona = "admin",
): Promise<void> {
  const api = await apiAs(persona);
  try {
    const response = await api.get(endpoint("/files/tree"));
    if (!response.ok()) {
      throw new Error(`Could not list folders to sweep: ${response.status()}`);
    }
    const { folders } = (await response.json()) as { folders: { id: string; name: string }[] };
    for (const folder of folders) {
      if (!prefixes.some((prefix) => folder.name.startsWith(prefix))) continue;
      await api.delete(endpoint(`/files/folders/${folder.id}`));
    }
  } finally {
    await api.dispose();
  }
}
