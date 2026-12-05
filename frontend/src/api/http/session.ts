/** What every request carries: the error type, the options, the token provider, impersonation and the handler for a disabled feature. */

export interface ApiErrorBody {
  error: string;
  message: string;
  details?: Record<string, unknown>;
  /** Set on `feature_disabled`: the flag that refused the call (§27). */
  feature?: string;
}

export class ApiError extends Error {
  readonly status: number;
  readonly code: string;
  readonly details: Record<string, unknown>;
  readonly correlationId: string;

  constructor(status: number, body: ApiErrorBody, correlationId: string) {
    super(body.message || body.error || `Request failed with ${status}`);
    this.name = "ApiError";
    this.status = status;
    this.code = body.error || "error";
    this.details = body.feature ? { feature: body.feature, ...(body.details ?? {}) } : (body.details ?? {});
    this.correlationId = correlationId;
  }

  /** The feature is switched off for this caller (§27) — not a permission. */
  get isFeatureDisabled(): boolean {
    return this.code === "feature_disabled";
  }

  /** Which flag refused the call, when one did. */
  get feature(): string | undefined {
    const key = this.details["feature"];
    return typeof key === "string" ? key : undefined;
  }

  /** No credential at all — the app should send the caller back to sign in. */
  get isUnauthorized(): boolean {
    return this.status === 401;
  }

  /** Authenticated, but the role does not carry the permission. */
  get isForbidden(): boolean {
    return this.status === 403;
  }

  get isNotFound(): boolean {
    return this.status === 404;
  }

  /** The permissions the caller was missing, when the server named them. */
  get missingPermissions(): string[] {
    const missing = this.details["missing_labels"] ?? this.details["missing"];
    return Array.isArray(missing) ? missing.map(String) : [];
  }
}

export interface RequestOptions {
  method?: "GET" | "POST" | "PUT" | "PATCH" | "DELETE";
  /** Serialised into the query string; `undefined` and `""` are dropped. */
  params?: Record<string, unknown>;
  body?: unknown;
  signal?: AbortSignal;
  headers?: Record<string, string>;
}

/** Called when any request is refused as `feature_disabled` (§27). */
export let onFeatureDisabled: ((feature: string | undefined) => void) | null = null;

export function setFeatureDisabledHandler(handler: ((feature: string | undefined) => void) | null): void {
  onFeatureDisabled = handler;
}

/** Supplies a fresh bearer token. Set once, when auth initialises. */
/** `fresh` asks for a newly minted token rather than one still inside its validity window. */
export type TokenProvider = (fresh?: boolean) => string | null | Promise<string | null>;

export let tokenProvider: TokenProvider = () => null;

export function setTokenProvider(provider: TokenProvider): void {
  tokenProvider = provider;
}

/**
 * A fresh bearer token, for the one caller that is not `fetch`.
 *
 * A browser's `WebSocket` constructor cannot set an `Authorization` header, so
 * the live channel has to carry the token itself. Reading it through the same
 * provider every request uses means the socket reconnects with a refreshed
 * token rather than a copy captured when the tab was opened. `fresh` is for
 * when the server has refused the current one although it has not expired by
 * the browser's clock (skew, or a session ended server-side).
 */
export function accessToken(fresh = false): Promise<string | null> {
  return Promise.resolve(tokenProvider(fresh));
}

/**
 * Who the caller is currently acting as, if anyone (§12).
 *
 * A header rather than a second token, deliberately: the administrator's own
 * identity stays the one Keycloak proved, the server decides whether the
 * impersonation is allowed, and every audit row carries both sides. A token
 * minted for the target would lose the first of those and with it the point of
 * auditing an impersonated action at all.
 */
export let impersonating: string | null = null;

export function setImpersonation(userId: string | null): void {
  impersonating = userId;
}

export function getImpersonation(): string | null {
  return impersonating;
}
