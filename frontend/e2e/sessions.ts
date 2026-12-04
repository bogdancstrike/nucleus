import { expect, request } from "@playwright/test";

import { PERSONAS } from "./auth";

/**
 * Sessions of their own, for the specs that revoke one.
 *
 * A direct grant against Keycloak opens a session nobody else is using, so a
 * spec can revoke it without signing out a browser another spec replays.
 */
const KEYCLOAK = process.env["KEYCLOAK_URL"] ?? "http://localhost:8080";

/**
 * A token of this spec's own, and the session id inside it.
 *
 * Deliberately not `apiAs`, which caches one token per persona for the whole
 * worker: revoking that session would sign every other spec's sweep out of
 * the same account. A fresh direct grant is its own session, so revoking it
 * damages nothing else.
 */
export async function freshToken(persona: keyof typeof PERSONAS) {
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
    expect(response.ok(), `Keycloak refused a direct grant: ${response.status()}`).toBe(true);
    const token = ((await response.json()) as { access_token: string }).access_token;
    // The session id is a claim in the token, and it is what a revocation is
    // checked against — so the test reads it rather than guessing.
    const claims = JSON.parse(
      Buffer.from(token.split(".")[1]!, "base64url").toString("utf8"),
    ) as { sid?: string };
    return { token, sid: String(claims.sid ?? "") };
  } finally {
    await context.dispose();
  }
}

/** A caller carrying exactly that token and nothing cached. */
export async function callerFor(token: string) {
  return request.newContext({ extraHTTPHeaders: { Authorization: `Bearer ${token}` } });
}
