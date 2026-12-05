import AxeBuilder from "@axe-core/playwright";
import { expect, test } from "@playwright/test";

import { apiAs, endpoint, namespaced } from "./api";
import { signIn, storageStateFor } from "./auth";
import { TAG, allBox, choose, made, onlyOurs, rowBox, scratch } from "./bulk.helpers";

/**
 * One change over many records, against the real stack (§43, §75).
 *
 * The claims only a browser and a database together can make:
 *
 * **The preview counts what the server would touch**, not what the page can
 * see. A filter selection is resolved by the list's own query, so this ticks
 * nothing and selects a filter, then checks the number against the header's
 * own count.
 *
 * **A partial result is reported.** One record is deleted out from under the
 * gesture between the preview and the confirm, which is the race that happens
 * for real and the state the result panel exists to show.
 *
 * **It is audited per record.** Fifty records changed by one gesture must
 * leave the ledger saying what fifty single edits would have said — read back
 * from `/admin/audit`, not from the response.
 *
 * Every test works on tickets it created and removes them however it ends: the
 * seeded dataset is what the rest of the suite measures against, and a bulk
 * suite that leaves rows behind is the one most likely to break a test nobody
 * connects to this file.
 */

test.describe.configure({ mode: "serial" });
test.use({ storageState: storageStateFor("admin") });

test.afterEach(async () => {
  const ids = made.splice(0, made.length);
  if (ids.length === 0) return;
  const api = await apiAs("admin");
  try {
    for (const id of ids) {
      // Not asserted: half of these are already gone, which is the point of
      // some of the tests. A failure here would report the cleanup rather than
      // the test.
      await api.delete(endpoint(`/records/ticket/${id}`));
    }
  } finally {
    await api.dispose();
  }
});

test("the preview counts the filtered set, not the page", async ({ page }) => {
  const ids = await scratch();
  await signIn(page, "admin", "/tickets");
  await onlyOurs(page, ids.length);

  // One row ticked, then the whole filtered set — the two decisions §75 wants
  // reported separately.
  await rowBox(page).check();
  await expect(page.getByTestId("bulk-count")).toContainText("1 ticket selected");

  await page.getByTestId("bulk-select-all").click();
  await expect(page.getByTestId("bulk-count")).toContainText(`${ids.length} tickets selected`);

  await page.getByTestId("bulk-update").click();
  await choose(page, "priority", "HIGH");

  const preview = page.getByTestId("bulk-preview");
  await expect(preview).toBeVisible();
  await expect(preview).toContainText(`${ids.length} tickets`);
  // The split, from the server: one ticked by hand, the rest by the filter.
  await expect(preview).toContainText("1 selected by hand");
  await expect(preview).toContainText(`${ids.length - 1} matched by the filter`);
  // And the names, so the count is checkable against something.
  await expect(preview).toContainText(TAG);
});

test("one gesture changes every record, and the ledger says so per record", async ({
  page,
}) => {
  const ids = await scratch();
  await signIn(page, "admin", "/tickets");
  await onlyOurs(page, ids.length);

  await allBox(page).check();
  await expect(page.getByTestId("bulk-count")).toContainText(`${ids.length} tickets selected`);

  await page.getByTestId("bulk-update").click();
  await choose(page, "priority", "CRITICAL");
  await expect(page.getByTestId("bulk-preview")).toBeVisible();
  await page.getByTestId("bulk-confirm").click();

  const result = page.getByTestId("bulk-result");
  await expect(result).toBeVisible();
  await expect(result).toContainText(`Updated ${ids.length} tickets`);
  await page.getByTestId("bulk-done").click();

  // Read back from the server: the page's own answer is not evidence.
  const api = await apiAs("admin");
  try {
    for (const id of ids) {
      const record = await (await api.get(endpoint(`/records/ticket/${id}`))).json();
      const priority = (record as { fields: { name: string; value: unknown }[] }).fields.find(
        (field) => field.name === "priority",
      );
      expect(priority?.value).toBe("CRITICAL");
    }

    // One ledger row per record, because that is what fifty single edits would
    // have left. A bulk that audits itself once is a bulk whose third record
    // cannot be traced.
    const ledger = await (
      // `namespaced`, not `endpoint`: the ledger lives at `/platform/admin/audit`
      // rather than under `/platform/api`.
      await api.get(namespaced("/admin/audit"), {
        params: { resource_type: "ticket", action: "UPDATE", page_size: "100" },
      })
    ).json();
    const touched = new Set(
      (ledger as { items: { resource_id: string }[] }).items.map((entry) => entry.resource_id),
    );
    for (const id of ids) expect(touched.has(id), id).toBe(true);
  } finally {
    await api.dispose();
  }
});

test("a record deleted under the gesture is reported, and the rest still land", async ({
  page,
}) => {
  const ids = await scratch();
  await signIn(page, "admin", "/tickets");
  await onlyOurs(page, ids.length);

  await allBox(page).check();
  await page.getByTestId("bulk-update").click();
  await choose(page, "priority", "LOW");
  await expect(page.getByTestId("bulk-preview")).toBeVisible();

  // The race that happens for real: somebody else finishes with one of these
  // between the preview and the confirmation.
  const api = await apiAs("admin");
  try {
    const gone = await api.delete(endpoint(`/records/ticket/${ids[0]!}`));
    expect(gone.status()).toBe(200);
  } finally {
    await api.dispose();
  }

  await page.getByTestId("bulk-confirm").click();
  const result = page.getByTestId("bulk-result");
  await expect(result).toBeVisible();
  // The two that existed were changed. A gesture that rolled back on one
  // missing row would report a failure about a list that did not change.
  await expect(result).toContainText(`Updated ${ids.length - 1} tickets`);

  const check = await apiAs("admin");
  try {
    for (const id of ids.slice(1)) {
      const record = await (await check.get(endpoint(`/records/ticket/${id}`))).json();
      const priority = (record as { fields: { name: string; value: unknown }[] }).fields.find(
        (field) => field.name === "priority",
      );
      expect(priority?.value).toBe("LOW");
    }
  } finally {
    await check.dispose();
  }
});

test("deleting a selection removes exactly those records", async ({ page }) => {
  const ids = await scratch(2);
  await signIn(page, "admin", "/tickets");
  await onlyOurs(page, ids.length);

  await allBox(page).check();
  await page.getByTestId("bulk-delete").click();
  await expect(page.getByTestId("bulk-preview")).toBeVisible();
  await page.getByTestId("bulk-confirm").click();
  await expect(page.getByTestId("bulk-result")).toContainText("Deleted");
  await page.getByTestId("bulk-done").click();

  const api = await apiAs("admin");
  try {
    for (const id of ids) {
      expect((await api.get(endpoint(`/records/ticket/${id}`))).status(), id).toBe(404);
    }
  } finally {
    await api.dispose();
  }
});

test("ticking a row selects it rather than opening the record", async ({ page }) => {
  // The defect a component test found first: adding row selection to a table
  // whose rows navigate on click made the checkbox open the record, and the
  // reader lost the page they were selecting on.
  await scratch(1);
  await signIn(page, "admin", "/tickets");
  await onlyOurs(page, 1);

  await rowBox(page).check();
  await expect(page).toHaveURL(/\/tickets\?/);
  await expect(page.getByTestId("bulk-bar")).toBeVisible();
});

test("a reader who may not write is refused on the control", async ({ browser }) => {
  await scratch(1);
  const context = await browser.newContext({ storageState: storageStateFor("analyst") });
  const analyst = await context.newPage();
  try {
    // An analyst reads every record and writes none. The refusal belongs on
    // the button, not after a confirmation (§76).
    await signIn(analyst, "analyst", `/tickets?q=${TAG}`);
    await expect(analyst.getByTestId("ticket-queue")).toBeVisible();
    await rowBox(analyst).check();

    await expect(analyst.getByTestId("bulk-delete")).toBeDisabled();
    await expect(analyst.getByTestId("bulk-update")).toBeDisabled();
  } finally {
    await context.close();
  }
});

test("the selection bar and its dialog are legible and keyboard-reachable", async ({ page }) => {
  await scratch(2);
  await signIn(page, "admin", "/tickets");
  await onlyOurs(page, 2);

  await allBox(page).check();
  await page.getByTestId("bulk-delete").click();
  await expect(page.getByTestId("bulk-preview")).toBeVisible();
  await page.waitForFunction(() =>
    document.getAnimations().every((animation) =>
        // An infinite animation (the Live dot's pulse) never stops; it is decoration, not a transition.
        animation.playState !== "running" || animation.effect?.getTiming().iterations === Infinity),
  );

  // Scoped to the page's own content, as every other axe test here is: the
  // shell has its own known issues in the dark appearance and they are not
  // this feature's to report. The dialog is a portal outside `#nu-main`, so it
  // is included by name.
  const audit = await new AxeBuilder({ page })
    .include("#nu-main")
    .include(".ant-modal-root")
    .analyze();
  const serious = audit.violations.filter((violation) =>
    ["serious", "critical"].includes(violation.impact ?? ""),
  );
  expect(
    serious.map((violation) => ({
      id: violation.id,
      nodes: violation.nodes.map((node) => `${node.target.join(" ")} :: ${node.failureSummary}`),
    })),
  ).toEqual([]);
});
