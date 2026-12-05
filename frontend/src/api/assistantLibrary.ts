/**
 * The assistant's library (§41): projects that group conversations under
 * their own instructions, saved prompts, and the Data-mode tools a reader can
 * switch off. Every row is private to its owner; all of it needs `ai.use`.
 *
 * Switching a tool off is not here: it is the `assistant.tools_off`
 * preference, saved through `/api/me` like the rest of the assistant settings.
 */
import { request } from "./client";

export interface AssistantProject {
  id: string;
  name: string;
  /** Added after the reader's own instructions in every conversation filed here (≤4000). */
  instructions: string;
  conversation_count: number;
  created_at: string;
  updated_at: string;
}

export interface SavedPrompt {
  id: string;
  title: string;
  text: string;
  created_at: string;
  used_at: string | null;
}

export interface AssistantTool {
  name: string;
  label: string;
  description: string;
  enabled: boolean;
}

interface Page<T> {
  items: T[];
  total: number;
}

/** Names are one line of at most 80 characters; texts at most 4000. */
export const LIBRARY_LIMITS = { name: 80, text: 4000 } as const;

const BASE = "/api/assistant";

export const libraryApi = {
  projects: (signal?: AbortSignal) => request<Page<AssistantProject>>(`${BASE}/projects`, { signal }),
  createProject: (body: { name: string; instructions?: string }) =>
    request<AssistantProject>(`${BASE}/projects`, { method: "POST", body }),
  updateProject: (id: string, body: { name?: string; instructions?: string }) =>
    request<AssistantProject>(`${BASE}/projects/${id}`, { method: "PATCH", body }),
  removeProject: (id: string) =>
    request<{ id: string; deleted: boolean; unassigned: number }>(`${BASE}/projects/${id}`, { method: "DELETE" }),

  prompts: (signal?: AbortSignal) => request<Page<SavedPrompt>>(`${BASE}/prompts`, { signal }),
  createPrompt: (body: { title: string; text: string }) =>
    request<SavedPrompt>(`${BASE}/prompts`, { method: "POST", body }),
  updatePrompt: (id: string, body: { title?: string; text?: string }) =>
    request<SavedPrompt>(`${BASE}/prompts/${id}`, { method: "PATCH", body }),
  removePrompt: (id: string) => request<{ id: string; deleted: boolean }>(`${BASE}/prompts/${id}`, { method: "DELETE" }),
  usePrompt: (id: string) => request<SavedPrompt>(`${BASE}/prompts/${id}/use`, { method: "POST" }),

  tools: (signal?: AbortSignal) => request<AssistantTool[]>(`${BASE}/tools`, { signal }),
};
