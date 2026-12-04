import { API_PREFIX } from "@/config";

/** The live channel's address, on whichever origin served the app. */
export function socketUrl(): string {
  const base = window.location.origin.replace(/^http/, "ws");
  return `${base}${API_PREFIX}/live`;
}

/** The server's `{"type": "error", "error": "unauthorized"}` frame, and nothing that merely mentions it. */
export function isRefusal(raw: string): boolean {
  if (!raw.includes("unauthorized")) return false;
  try {
    const frame = JSON.parse(raw) as { type?: unknown; error?: unknown };
    return frame.type === "error" && frame.error === "unauthorized";
  } catch {
    return false;
  }
}
