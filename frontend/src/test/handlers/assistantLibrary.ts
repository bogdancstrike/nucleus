/**
 * The assistant's library (§41) — projects, saved prompts and the Data-mode
 * tools — mocked with in-memory state a test can read back. Conversations
 * themselves (and their `project_id`) are in `assistant.ts`.
 */
import { http, HttpResponse } from "msw";

import type { AssistantProject, AssistantTool, SavedPrompt } from "@/api/assistantLibrary";

import { assistantState } from "./assistant";

const at = "2026-12-01T09:00:00Z";

const seedProjects = (): AssistantProject[] => [
  { id: "p-1", name: "Board pack", instructions: "Figures in EUR.", conversation_count: 0, created_at: at, updated_at: at },
];
const seedPrompts = (): SavedPrompt[] => [
  { id: "sp-1", title: "Weekly summary", text: "Summarise what changed this week.", created_at: at, used_at: at },
  { id: "sp-2", title: "SLA check", text: "Which tickets are closest to their SLA?", created_at: at, used_at: null },
];
export const LIBRARY_TOOLS: AssistantTool[] = [
  { name: "search_records", label: "Search records", description: "Find records by words.", enabled: true },
  { name: "run_analysis", label: "Run analysis", description: "Count and sum across a dataset.", enabled: true },
];

export const libraryState = { projects: seedProjects(), prompts: seedPrompts(), used: [] as string[] };

export function resetLibrary() {
  libraryState.projects = seedProjects();
  libraryState.prompts = seedPrompts();
  libraryState.used = [];
}

const counted = (project: AssistantProject) => ({
  ...project,
  conversation_count: assistantState.conversations.filter((c) => c.project_id === project.id).length,
});

const API = "/platform/api/assistant";

export const assistantLibraryHandlers = [
  http.get(`${API}/projects`, () =>
    HttpResponse.json({ items: libraryState.projects.map(counted), total: libraryState.projects.length })),
  http.post(`${API}/projects`, async ({ request }) => {
    const body = (await request.json()) as { name: string; instructions?: string };
    const made = { id: `p-${libraryState.projects.length + 1}`, name: body.name, instructions: body.instructions ?? "", conversation_count: 0, created_at: at, updated_at: at };
    libraryState.projects.push(made);
    return HttpResponse.json(made, { status: 201 });
  }),
  http.patch(`${API}/projects/:id`, async ({ params, request }) => {
    const project = libraryState.projects.find((p) => p.id === params["id"]);
    if (!project) return HttpResponse.json({ error: "not_found", message: "That project does not exist." }, { status: 404 });
    Object.assign(project, (await request.json()) as object);
    return HttpResponse.json(counted(project));
  }),
  http.delete(`${API}/projects/:id`, ({ params }) => {
    const id = String(params["id"]);
    libraryState.projects = libraryState.projects.filter((p) => p.id !== id);
    let unassigned = 0;
    for (const convo of assistantState.conversations) {
      if (convo.project_id === id) { convo.project_id = null; unassigned += 1; }
    }
    return HttpResponse.json({ id, deleted: true, unassigned });
  }),
  http.get(`${API}/prompts`, () => HttpResponse.json({ items: libraryState.prompts, total: libraryState.prompts.length })),
  http.post(`${API}/prompts`, async ({ request }) => {
    const body = (await request.json()) as { title: string; text: string };
    const made = { id: `sp-${libraryState.prompts.length + 1}`, ...body, created_at: at, used_at: null };
    libraryState.prompts.unshift(made);
    return HttpResponse.json(made, { status: 201 });
  }),
  http.patch(`${API}/prompts/:id`, async ({ params, request }) => {
    const prompt = libraryState.prompts.find((p) => p.id === params["id"]);
    if (!prompt) return HttpResponse.json({ error: "not_found", message: "Gone" }, { status: 404 });
    Object.assign(prompt, (await request.json()) as object);
    return HttpResponse.json(prompt);
  }),
  http.delete(`${API}/prompts/:id`, ({ params }) => {
    libraryState.prompts = libraryState.prompts.filter((p) => p.id !== params["id"]);
    return HttpResponse.json({ id: params["id"], deleted: true });
  }),
  http.post(`${API}/prompts/:id/use`, ({ params }) => {
    const prompt = libraryState.prompts.find((p) => p.id === params["id"]);
    if (!prompt) return HttpResponse.json({ error: "not_found", message: "Gone" }, { status: 404 });
    libraryState.used.push(prompt.id);
    prompt.used_at = "2026-12-05T10:00:00Z";
    return HttpResponse.json(prompt);
  }),
  http.get(`${API}/tools`, () => HttpResponse.json(LIBRARY_TOOLS)),
];
