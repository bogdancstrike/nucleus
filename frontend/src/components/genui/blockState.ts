/**
 * A block's state, kept per answer — OpenUI's recommended `initialState` /
 * `onStateUpdate` pairing. The values the reader set (slider positions, a
 * half-filled form) survive a reload and coming back to the conversation.
 * Kept in this browser's localStorage, keyed by message and block, debounced,
 * and capped so an old conversation's leftovers cannot grow without limit.
 */
const PREFIX = "nu_genui_state:";
const MAX_ENTRIES = 200;
const MAX_BYTES = 20_000;

export function loadBlockState(key: string | undefined): Record<string, unknown> | undefined {
  if (!key) return undefined;
  try {
    const raw = window.localStorage.getItem(PREFIX + key);
    const parsed: unknown = raw ? JSON.parse(raw) : undefined;
    return parsed && typeof parsed === "object" && !Array.isArray(parsed) ? (parsed as Record<string, unknown>) : undefined;
  } catch {
    return undefined;
  }
}

export function saveBlockState(key: string | undefined, state: Record<string, unknown>): void {
  if (!key) return;
  try {
    const text = JSON.stringify(state);
    if (text.length > MAX_BYTES) return;
    window.localStorage.setItem(PREFIX + key, text);
    prune();
  } catch {
    // Storage full or unavailable: the block still works, it just does not remember.
  }
}

function prune(): void {
  const keys = Object.keys(window.localStorage).filter((k) => k.startsWith(PREFIX));
  if (keys.length <= MAX_ENTRIES) return;
  for (const key of keys.slice(0, keys.length - MAX_ENTRIES)) window.localStorage.removeItem(key);
}

/** The message the chat sends to ask for a block to be fixed: what failed, by statement. */
export function repairRequest(errors: { message: string; statementId?: string; component?: string; severity?: string }[]): string {
  const lines = errors.filter((e) => e.severity !== "warning").slice(0, 8)
    .map((e) => `- ${[e.statementId, e.component].filter(Boolean).join(" / ") || "block"}: ${e.message}`);
  return `The interactive part of your last answer could not be drawn:\n${lines.join("\n")}\nPlease send a corrected openui-lang block.`;
}
