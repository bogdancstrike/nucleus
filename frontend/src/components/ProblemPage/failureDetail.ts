/**
 * A failure, said in one line a person can read.
 *
 * When the API is down the proxy in front of it answers instead, and what it
 * answers is an HTML page — `<html><head><title>502 Bad Gateway</title>…` plus
 * a kilobyte of padding meant for old browsers. That body used to arrive here
 * as the error's message and be printed verbatim. A page's `<title>` is the
 * only part worth keeping; markup is never shown, and anything long is cut.
 */
import { ApiError } from "@/api/client";

const LIMIT = 160;

export function failureDetail(error: unknown): string | null {
  const status = error instanceof ApiError ? error.status : null;
  const raw = error instanceof Error ? error.message : typeof error === "string" ? error : "";
  let text = raw.trim();
  if (/<\s*(html|head|body|!doctype)/i.test(text)) {
    const title = /<title[^>]*>([^<]*)<\/title>/i.exec(text)?.[1]?.trim();
    text = title || "";
  }
  // `fetch` refusing to connect says "Failed to fetch" / "NetworkError…".
  if (!status && /failed to fetch|networkerror|load failed/i.test(text)) text = "No response — the connection was refused";
  text = text.replace(/\s+/g, " ").slice(0, LIMIT);
  if (status && !text.includes(String(status))) text = text ? `${status} · ${text}` : `HTTP ${status}`;
  return text || null;
}
