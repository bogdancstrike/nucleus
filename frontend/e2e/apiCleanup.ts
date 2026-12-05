/** Putting the seeded data back after a test: task status, boards, automations, calendar events, mail threads and roles. */

import { apiAs, endpoint, namespaced } from "./apiAuth";
import { type Persona } from "./auth";

/**
 * Put a task back in the lane it was taken from.
 *
 * The board spec moves a card between lanes and moved it back at the end of
 * the happy path — so a run that failed anywhere in between left the task
 * where it had dragged it. That is a *ratchet*: `NEW` lost one task per failed
 * run until it held none, after which every later run failed for want of a
 * card to drag, draining the lane further. Restoring through the API in an
 * unconditional `afterEach` is what breaks it.
 *
 * Found by reference rather than by id because the reference is what the card
 * shows; the lookup is the explorer's own query, so it cannot disagree with
 * the list the board drew.
 */
export async function restoreTaskStatus(
  reference: string,
  status: string,
  persona: Persona = "admin",
): Promise<void> {
  const api = await apiAs(persona);
  try {
    const found = await api.post(endpoint("/explorer/query"), {
      data: {
        resource_type: "task",
        filters: { reference },
        columns: ["reference", "status"],
        page_size: 1,
      },
    });
    if (!found.ok()) return;
    const { items } = (await found.json()) as { items: { id: string; status: string }[] };
    const task = items[0];
    if (!task || task.status === status) return;

    const current = await api.get(endpoint(`/records/task/${task.id}`));
    if (!current.ok()) return;
    const { updated_at } = (await current.json()) as { updated_at: string };
    await api.put(endpoint(`/records/task/${task.id}`), {
      // The same optimistic-concurrency contract every write uses (§73): a
      // restore that ignored the version would be the one write in the suite
      // that could clobber a concurrent edit.
      data: { status, expected_updated_at: updated_at },
    });
  } finally {
    await api.dispose();
  }
}

/**
 * Delete these boards, by id.
 *
 * By id and not by name prefix: the same mistake `sweepSavedSearches`
 * documents. A board takes its lanes and cards with it, which is the one place
 * a cascade is right — the board is the thing that was created.
 */
export async function sweepBoards(ids: string[], persona: Persona = "admin"): Promise<void> {
  if (ids.length === 0) return;
  const api = await apiAs(persona);
  try {
    for (const id of ids) {
      await api.delete(endpoint(`/kanban/boards/${id}`));
    }
  } finally {
    await api.dispose();
  }
}

/**
 * Withdraw automations this suite created, by id (§49).
 *
 * By id and never by name prefix, for the reason `sweepSavedSearches`
 * documents: under `fullyParallel` a prefix match deletes a sibling test's
 * fixture mid-test, and the failure reads as a product bug.
 */
export async function sweepAutomations(
  ids: string[],
  persona: Persona = "admin",
): Promise<void> {
  if (ids.length === 0) return;
  const api = await apiAs(persona);
  try {
    for (const id of ids) {
      await api.delete(endpoint(`/automations/rules/${id}`));
    }
  } finally {
    await api.dispose();
  }
}

/**
 * Cancel calendar events this suite created, by id (§19).
 *
 * By id and never by title prefix, for the reason `sweepSavedSearches`
 * documents. Cancelling rather than deleting is what the endpoint does — the
 * row is kept for the audit trail — which is enough: a cancelled event is out
 * of the reader's way.
 */
export async function sweepCalendarEvents(
  ids: string[],
  persona: Persona = "admin",
): Promise<void> {
  if (ids.length === 0) return;
  const api = await apiAs(persona);
  try {
    for (const id of ids) {
      await api.delete(endpoint(`/calendar/events/${id}`));
    }
  } finally {
    await api.dispose();
  }
}

/**
 * Remove mail threads this suite created, by id (§14).
 *
 * Twice each: the endpoint bins a thread on the first call and deletes it on
 * the second, which is the product's own two-press rule. A sweep that pressed
 * once would leave the bin filling up with every run.
 */
export async function sweepMailThreads(
  ids: string[],
  persona: Persona = "admin",
): Promise<void> {
  if (ids.length === 0) return;
  const api = await apiAs(persona);
  try {
    for (const id of ids) {
      await api.delete(endpoint(`/mail/threads/${id}`));
      await api.delete(endpoint(`/mail/threads/${id}`));
    }
  } finally {
    await api.dispose();
  }
}

/**
 * Remove roles this suite created, by code (§13).
 *
 * A built-in role is refused by the endpoint, so this cannot damage the five
 * the seed writes even if a test passes one by mistake.
 */
export async function sweepRoles(
  codes: string[],
  persona: Persona = "admin",
): Promise<void> {
  if (codes.length === 0) return;
  const api = await apiAs(persona);
  try {
    for (const code of codes) {
      await api.delete(namespaced(`/admin/roles/${code}`));
    }
  } finally {
    await api.dispose();
  }
}
