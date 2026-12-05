/** The AI dashboard widgets' calls (§41): the briefing, and composing an AI chart. */
import { request } from "./client";

/** A fact the AI briefing reads: what one widget drew for this reader. */
export interface WidgetFact {
  title: string;
  kind: string;
  description?: string;
  total?: number | null;
  rows: { label: string; values: Record<string, number | null> }[];
}

export interface WidgetBrief {
  text: string;
  source: "ai" | "fallback";
  model: string | null;
  widgets: number;
  generated_at: string;
  cached: boolean;
}

const BASE = "/api/assistant/widgets";

export const aiWidgetsApi = {
  brief: (body: { title: string; facts: WidgetFact[]; focus?: string; refresh?: boolean }, signal?: AbortSignal) =>
    request<WidgetBrief>(`${BASE}/brief`, { method: "POST", body, signal }),
  program: (body: { prompt: string }) =>
    request<{ prompt: string; program: string; model: string }>(`${BASE}/program`, { method: "POST", body }),
};
