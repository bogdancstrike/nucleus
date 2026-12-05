/** Finding what a test needs in the seed — a retryable job, a stored file — and writing a report or dashboard for it. */

import { apiAs, endpoint, namespaced } from "./apiAuth";
import { type Persona } from "./auth";

/**
 * One job of a given status that the console would really retry (§23).
 *
 * Asked of the API rather than picked off the console's first page, which is
 * what the retry spec used to do. A retry spends an attempt irreversibly, so
 * the retryable rows drain with use and the ones `--sync-jobs` adds carry
 * seed-relative timestamps — they sort into the middle of a thirty-row status
 * filter, not the top of it. The spec then failed on its own guard while three
 * perfectly good candidates sat on page two.
 *
 * `can_retry` comes from the server, so this asks the same question the button
 * answers: terminal, within its attempts, and a kind this console owns.
 */
export async function findRetryableJob(
  status: string,
  persona: Persona = "admin",
): Promise<{ reference: string; attempt: number } | null> {
  const api = await apiAs(persona);
  try {
    for (let page = 1; page <= 5; page += 1) {
      const response = await api.get(namespaced("/admin/jobs"), {
        params: { status, page, page_size: 50 },
      });
      if (!response.ok()) {
        throw new Error(`Could not list jobs: ${response.status()} ${await response.text()}`);
      }
      const body = (await response.json()) as {
        items: { reference: string; attempt: number; can_retry: boolean }[];
        pages: number;
      };
      const found = body.items.find((job) => job.can_retry);
      if (found) return { reference: found.reference, attempt: found.attempt };
      if (page >= body.pages) break;
    }
    return null;
  } finally {
    await api.dispose();
  }
}

/**
 * Save a report through the API, and hand back its id and name (§28, §45).
 *
 * For the tests that are about what happens *to* a saved chart — putting it on
 * a dashboard, say — rather than about building one. Driving the chart builder
 * first would make each of those a test of the builder as well, and its
 * failure would read as a failure of the thing under test. The builder has its
 * own spec.
 */
export async function writeReport(
  report: Record<string, unknown>,
  persona: Persona = "admin",
): Promise<{ id: string; name: string }> {
  const api = await apiAs(persona);
  try {
    const response = await api.post(endpoint("/reports"), {
      data: {
        resource_type: "ticket",
        dimensions: ["severity"],
        metrics: [{ aggregation: "count" }],
        visualization: "bar",
        scope: "PRIVATE",
        ...report,
      },
    });
    if (!response.ok()) {
      throw new Error(`Could not save the report: ${response.status()} ${await response.text()}`);
    }
    const body = (await response.json()) as { id: string; name: string };
    return { id: body.id, name: body.name };
  } finally {
    await api.dispose();
  }
}

/**
 * Create a dashboard through the API, and hand back its id (§45).
 *
 * The wizard is the product's create flow and has its own coverage; a test
 * about what can be *added* to a dashboard should not walk three wizard steps
 * to get one.
 */
export async function writeDashboard(
  name: string,
  widgets: Record<string, unknown>[] = [{ kind: "ALERTS", title: "What needs attention" }],
  persona: Persona = "admin",
): Promise<string> {
  const api = await apiAs(persona);
  try {
    const response = await api.post(endpoint("/dashboards"), { data: { name, widgets } });
    if (!response.ok()) {
      throw new Error(
        `Could not create the dashboard: ${response.status()} ${await response.text()}`,
      );
    }
    return ((await response.json()) as { id: string }).id;
  } finally {
    await api.dispose();
  }
}

/**
 * One seeded file of a given kind, with the folder it lives in (§20).
 *
 * The library's own list is folder-scoped — a search narrows *this folder* —
 * so a test that wants "an image" has to know where the image is. Asked of the
 * API rather than guessed: `seed/blobs.py` decides which extensions exist and
 * how many, and a spec that hardcoded a folder would break the day the
 * generator moved one.
 */
export async function findStoredFile(
  extension: string,
  persona: Persona = "admin",
): Promise<{ id: string; name: string; folder_id: string | null }> {
  const api = await apiAs(persona);
  try {
    const response = await api.get(endpoint("/files"), {
      params: { q: `.${extension}`, page_size: 50 },
    });
    if (!response.ok()) {
      throw new Error(`Could not list files: ${response.status()}`);
    }
    const { items } = (await response.json()) as {
      items: { id: string; name: string; folder_id: string | null; status: string }[];
    };
    const found = items.find((item) => item.status === "READY" && item.name.endsWith(`.${extension}`));
    if (!found) {
      throw new Error(
        `No seeded .${extension} file is READY — run \`make seed\` and \`make sync-files\``,
      );
    }
    return { id: found.id, name: found.name, folder_id: found.folder_id };
  } finally {
    await api.dispose();
  }
}
