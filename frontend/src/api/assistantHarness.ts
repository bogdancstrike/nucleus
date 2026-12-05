/**
 * The assistant as a small harness (§41): how full a conversation's context
 * is, compacting it now, and the reader's assistant settings (kept in the
 * `assistant` preference section, saved through `/api/me`).
 */
import { request } from "./client";

/** How full a conversation's context is, in estimated tokens. */
export interface ContextUse {
  /** Everything sent each turn: the system prompt and the messages. */
  used: number;
  system?: number;
  messages?: number;
  budget: number;
  /** Older messages are summarised in place. */
  compacted: boolean;
}

/** Tokens in use. */
export const contextUsed = (context: ContextUse): number => context.used;

export type AssistantStyle = "concise" | "balanced" | "detailed" | "bullets" | "formal" | "friendly";

/** The `assistant` preference section. */
export interface AssistantSettings {
  style: AssistantStyle;
  /** The reader's own instructions, added to every conversation (≤2000). */
  instructions: string;
  /** Answers may carry live components (charts, calculators, maps). */
  rich_ui: boolean;
  /** Summarise older messages once the budget is three quarters full. */
  autocompact: boolean;
  context_budget: 4000 | 8000 | 16000 | 32000;
  /** Data-mode tools left out of every turn (names from `GET /api/assistant/tools`). */
  tools_off: string[];
}

export const ASSISTANT_DEFAULTS: AssistantSettings = {
  style: "balanced", instructions: "", rich_ui: true, autocompact: true, context_budget: 8000, tools_off: [],
};

export const STYLE_LABELS: Record<AssistantStyle, string> = {
  concise: "Concise", balanced: "Balanced", detailed: "Detailed", bullets: "Bullet points", formal: "Formal", friendly: "Friendly",
};

const BASE = "/api/assistant";

export const harnessApi = {
  compact: (id: string) => request<{ id: string; context?: ContextUse }>(`${BASE}/conversations/${id}/compact`, { method: "POST" }),
};
