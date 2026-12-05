import { afterEach, describe, expect, it, vi } from "vitest";

import type { AppMeta } from "@/api/meta";

import { SignInUnavailable, discoveryUrl, signInProbe } from "./bootProbe";

const meta = { auth: { url: "http://localhost:8080/", realm: "nucleus app", client_id: "spa" } } as unknown as AppMeta;
afterEach(() => vi.unstubAllGlobals());

describe("waiting for the sign-in service", () => {
  it("probes the realm's discovery document, not the API", async () => {
    const fetchMock = vi.fn().mockResolvedValue({ ok: false, type: "opaque" });
    vi.stubGlobal("fetch", fetchMock);
    expect(discoveryUrl(meta)).toBe("http://localhost:8080/realms/nucleus%20app/.well-known/openid-configuration");
    await expect(signInProbe(meta)(new AbortController().signal)).resolves.toBe(true);
    expect(fetchMock).toHaveBeenCalledWith(discoveryUrl(meta), expect.objectContaining({ mode: "no-cors" }));
  });

  it("is down while the connection is refused", async () => {
    vi.stubGlobal("fetch", vi.fn().mockRejectedValue(new TypeError("Failed to fetch")));
    await expect(signInProbe(meta)(new AbortController().signal)).resolves.toBe(false);
  });

  it("carries the meta and the original failure", () => {
    const cause = new Error("kc down");
    const error = new SignInUnavailable(meta, cause);
    expect(error.meta).toBe(meta);
    expect(error.cause).toBe(cause);
    expect(error.name).toBe("SignInUnavailable");
  });
});
