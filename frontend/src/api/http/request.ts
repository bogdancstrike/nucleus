/** Sending a request: the last failure and the sign-out handler, the correlation id, the query string, the JSON round trip, errors turned into `ApiError`, and downloads. */

import { API_PREFIX, CORRELATION_HEADER } from "@/config";
import { asText } from "@/lib/text";
import { ApiError, impersonating, onFeatureDisabled, tokenProvider, type ApiErrorBody, type RequestOptions } from "./session";

/**
 * The correlation id of the most recent failed request.
 *
 * Kept because the surface that needs it most cannot be handed it: a component
 * that throws while rendering a bad response reaches the error boundary with a
 * `TypeError`, not an `ApiError`, and the boundary has no way back to the call
 * that supplied the value. Almost always that call is the one that just
 * failed, or the last one that did — so a page that broke has a reference
 * somebody can look up instead of "it went white".
 *
 * A single slot rather than a list: the id is a hint for a human, and a page
 * offering six of them has offered none.
 */
export let lastFailure: string | null = null;

export function lastFailedCorrelationId(): string | null {
  return lastFailure;
}

/** Called whenever a request comes back 401, so the shell can react once. */
export let onUnauthorized: (() => void) | null = null;

export function setUnauthorizedHandler(handler: (() => void) | null): void {
  onUnauthorized = handler;
}

export function newCorrelationId(): string {
  if (typeof crypto !== "undefined" && "randomUUID" in crypto) {
    return crypto.randomUUID().replace(/-/g, "");
  }
  return Math.random().toString(16).slice(2).padEnd(32, "0");
}

export function buildQuery(params: Record<string, unknown> | undefined): string {
  if (!params) return "";
  const search = new URLSearchParams();
  for (const [key, value] of Object.entries(params)) {
    if (value === undefined || value === null || value === "") continue;
    if (Array.isArray(value)) {
      // The API reads repeated values as a comma-separated list, which is what
      // `core/query.py` splits on.
      const joined = value.filter((v) => v !== undefined && v !== null && v !== "").join(",");
      if (joined) search.set(key, joined);
    } else {
      search.set(key, asText(value));
    }
  }
  const query = search.toString();
  return query ? `?${query}` : "";
}

export async function request<T>(path: string, options: RequestOptions = {}): Promise<T> {
  const { method = "GET", params, body, signal, headers = {} } = options;
  const correlationId = newCorrelationId();
  // Keycloak may refresh an almost-expired token before returning it. Awaiting
  // here keeps freshness in one place instead of asking every API module to
  // remember to refresh first.
  const token = await tokenProvider();

  const response = await fetch(`${API_PREFIX}${path}${buildQuery(params)}`, {
    method,
    signal,
    headers: {
      Accept: "application/json",
      [CORRELATION_HEADER]: correlationId,
      ...(body === undefined ? {} : { "Content-Type": "application/json" }),
      ...(token ? { Authorization: `Bearer ${token}` } : {}),
      ...(impersonating ? { "X-Impersonate-User": impersonating } : {}),
      ...headers,
    },
    ...(body === undefined ? {} : { body: JSON.stringify(body) }),
  });

  // The server echoes the id back; prefer its copy so the value in an error
  // message is provably the one it logged against.
  const echoed = response.headers.get(CORRELATION_HEADER) ?? correlationId;

  if (response.status === 204) return undefined as T;

  const text = await response.text();
  const parsed: unknown = text ? safeParse(text) : null;

  if (!response.ok) {
    lastFailure = echoed;
    if (response.status === 401) onUnauthorized?.();
    const failure = new ApiError(response.status, asErrorBody(parsed, response.status), echoed);
    if (failure.isFeatureDisabled) onFeatureDisabled?.(failure.feature);
    throw failure;
  }

  return parsed as T;
}

export function safeParse(text: string): unknown {
  try {
    return JSON.parse(text);
  } catch {
    return { error: "invalid_response", message: text.slice(0, 300) };
  }
}

export function asErrorBody(parsed: unknown, status: number): ApiErrorBody {
  if (parsed && typeof parsed === "object" && "error" in parsed) {
    return parsed as ApiErrorBody;
  }
  return { error: "error", message: `Request failed with ${status}` };
}

/**
 * Fetch a file and hand it to the browser to save (§30).
 *
 * A plain `<a href>` cannot do this: the download has to carry the bearer
 * token, and a browser navigation carries cookies rather than headers. So the
 * bytes are fetched like any other request and saved through an object URL.
 *
 * The filename comes from the server's `Content-Disposition` when it sends
 * one, because the server is what knows the format and the moment — a client
 * that names the file itself will eventually disagree with the file's contents.
 */
export async function download(
  path: string,
  options: RequestOptions & { fallbackName?: string } = {},
): Promise<void> {
  const { method = "GET", params, body, signal, headers = {}, fallbackName = "export" } = options;
  const correlationId = newCorrelationId();
  const token = await tokenProvider();

  const response = await fetch(`${API_PREFIX}${path}${buildQuery(params)}`, {
    method,
    signal,
    headers: {
      [CORRELATION_HEADER]: correlationId,
      ...(body === undefined ? {} : { "Content-Type": "application/json" }),
      ...(token ? { Authorization: `Bearer ${token}` } : {}),
      ...(impersonating ? { "X-Impersonate-User": impersonating } : {}),
      ...headers,
    },
    ...(body === undefined ? {} : { body: JSON.stringify(body) }),
  });

  const echoed = response.headers.get(CORRELATION_HEADER) ?? correlationId;

  if (!response.ok) {
    if (response.status === 401) onUnauthorized?.();
    // A failed download still answers with the JSON error envelope, so the
    // caller gets the same `ApiError` it would from any other call rather than
    // a saved file containing an error message.
    const text = await response.text();
    throw new ApiError(response.status, asErrorBody(safeParse(text), response.status), echoed);
  }

  const blob = await response.blob();
  const url = URL.createObjectURL(blob);
  const anchor = document.createElement("a");
  anchor.href = url;
  anchor.download = filenameFrom(response.headers.get("Content-Disposition")) ?? fallbackName;
  document.body.appendChild(anchor);
  anchor.click();
  anchor.remove();
  // Revoked on the next tick: revoking synchronously races the click in some
  // browsers and saves a zero-byte file.
  window.setTimeout(() => URL.revokeObjectURL(url), 0);
}

/** The `filename="…"` a Content-Disposition header carries, if any. */
export function filenameFrom(header: string | null): string | undefined {
  if (!header) return undefined;
  const quoted = /filename\*?=(?:UTF-8'')?"?([^";]+)"?/i.exec(header);
  return quoted?.[1] ? decodeURIComponent(quoted[1]) : undefined;
}

/**
 * A request body is a JSON *object*. The API refuses anything else with 400 —
 * an array, a bare string or number, `null` — so the type says so and the
 * compiler finds a call that would send one.
 */
// `any` rather than `unknown`: only an `any` index signature accepts interfaces.
// eslint-disable-next-line @typescript-eslint/no-explicit-any
export type JsonBody = Record<string, any> & { readonly length?: never };

export const api = {
  get: <T>(path: string, options?: Omit<RequestOptions, "method" | "body">) =>
    request<T>(path, { ...options, method: "GET" }),
  post: <T>(path: string, body?: JsonBody, options?: Omit<RequestOptions, "method" | "body">) =>
    request<T>(path, { ...options, method: "POST", body }),
  put: <T>(path: string, body?: JsonBody, options?: Omit<RequestOptions, "method" | "body">) =>
    request<T>(path, { ...options, method: "PUT", body }),
  patch: <T>(path: string, body?: JsonBody, options?: Omit<RequestOptions, "method" | "body">) =>
    request<T>(path, { ...options, method: "PATCH", body }),
  delete: <T>(path: string, options?: Omit<RequestOptions, "method" | "body">) =>
    request<T>(path, { ...options, method: "DELETE" }),
};
