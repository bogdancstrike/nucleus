/**
 * Whether a link target is a path inside this application.
 *
 * A leading `/` is not enough: `//evil.example` is protocol-relative and
 * leaves the origin, and browsers read a backslash as a slash, so
 * `/\evil.example` does the same. Anything rendered as a same-tab link from
 * text somebody typed — a chat message, an assistant answer — goes through
 * this, or it is an open redirect.
 */
export function isAppPath(raw: string): boolean {
  return raw.startsWith("/") && raw[1] !== "/" && raw[1] !== "\\";
}
