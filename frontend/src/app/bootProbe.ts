/**
 * What the boot page waits for, when the boot failed.
 *
 * The maintenance page reloads as soon as its probe answers. Pinging the API
 * is right when the API is what failed — but when the API answered and the
 * sign-in service did not, an API ping succeeds at once and the page reloaded
 * every few seconds into the same failure. So a sign-in failure is probed at
 * the sign-in service: its OIDC discovery document, fetched `no-cors` (an
 * opaque answer still proves it is up; a refused connection rejects).
 */
import type { AppMeta } from "@/api/meta";
import type { Probe } from "@/components/ProblemPage/useReconnect";

export class SignInUnavailable extends Error {
  constructor(readonly meta: AppMeta, readonly cause: unknown) {
    super("The sign-in service did not answer.");
    this.name = "SignInUnavailable";
  }
}

export function discoveryUrl(meta: AppMeta): string {
  return `${meta.auth.url.replace(/\/+$/, "")}/realms/${encodeURIComponent(meta.auth.realm)}/.well-known/openid-configuration`;
}

export function signInProbe(meta: AppMeta): Probe {
  return async (signal) => {
    try {
      await fetch(discoveryUrl(meta), { signal, mode: "no-cors", cache: "no-store", credentials: "omit" });
      return true;
    } catch {
      return false;
    }
  };
}
