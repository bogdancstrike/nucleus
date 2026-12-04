import { expect, test } from "@playwright/test";

import { namespaced } from "./api";
import { callerFor, freshToken } from "./sessions";

/**
 * The one spec that signs a whole account out, run after all the others.
 *
 * See `playwright.config.ts`: the `last` project depends on `chromium`, so
 * nothing that replays the operator's session is still running.
 */
function url(path = ""): string {
  return namespaced(`/security${path}`);
}

test("signing out everywhere else keeps the session that asked", async () => {
  /**
   * `revoke-others` means every session of the account but the one that
   * asked — including the operator's replayed browser session. Run alongside
   * the rest of the suite it signed out whichever operator spec was mid-way
   * (the walkthrough's operator stops landed on "Your session ended"), so it
   * lives in this file, which the `last` project runs once every other spec
   * has finished. The realm has five accounts and every one is signed in by
   * some spec, so a different persona would only move the problem.
   */
  // Two sessions on one account, which is the situation the sweep exists for.
  const other = await freshToken("operator");
  const mine = await freshToken("operator");
  const otherCaller = await callerFor(other.token);
  const myCaller = await callerFor(mine.token);

  try {
    // Both used, so both are recorded.
    expect((await otherCaller.get(url("/sessions"))).status()).toBe(200);
    expect((await myCaller.get(url("/sessions"))).status()).toBe(200);

    const swept = await myCaller.post(url("/sessions/revoke-others"));
    expect(swept.status()).toBe(200);
    expect((await swept.json()).revoked).toBeGreaterThanOrEqual(1);

    // This one still answers — an operation that signed you out too would
    // make its own result impossible to look at.
    expect((await myCaller.get(url("/sessions"))).status()).toBe(200);
    // And the other one does not.
    expect((await otherCaller.get(url("/sessions"))).status()).toBe(401);
  } finally {
    await otherCaller.dispose();
    await myCaller.dispose();
  }
});
