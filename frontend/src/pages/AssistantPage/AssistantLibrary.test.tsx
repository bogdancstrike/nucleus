import { screen, waitFor, within } from "@testing-library/react";
import userEvent from "@testing-library/user-event";
import { http, HttpResponse } from "msw";
import { Route, Routes } from "react-router-dom";
import { Grid } from "antd";
import { afterEach, beforeEach, describe, expect, it, vi } from "vitest";

import { titleFrom } from "@/components/assistant/chat/PromptModal";
import { meWithAi, resetAssistant } from "@/test/handlers/assistant";
import { libraryState, resetLibrary } from "@/test/handlers/assistantLibrary";
import { renderWithProviders } from "@/test/render";
import { server } from "@/test/server";

import AssistantPage from ".";

function renderAt(route: string) {
  return renderWithProviders(
    <Routes>
      {["/assistant", "/assistant/:conversationId"].map((path) => (
        <Route key={path} path={path} element={<AssistantPage />} />
      ))}
    </Routes>,
    { route },
  );
}

/** Answers `PUT /me` with what was saved, and keeps each patch. */
function savingPreferences() {
  const saved: Record<string, unknown>[] = [];
  let tools_off: string[] = [];
  server.use(http.put("/platform/api/me", async ({ request }) => {
    const body = (await request.json()) as { preferences: { assistant?: { tools_off?: string[] } } };
    saved.push(body.preferences);
    tools_off = body.preferences.assistant?.tools_off ?? tools_off;
    return HttpResponse.json({ preferences: { assistant: { style: "balanced", instructions: "", rich_ui: true, autocompact: true, context_budget: 8000, tools_off } } });
  }));
  return saved;
}

beforeEach(() => {
  resetAssistant();
  resetLibrary();
  server.use(meWithAi());
  // A desktop: the rail and the chat side by side.
  vi.spyOn(Grid, "useBreakpoint").mockReturnValue({ md: true, lg: true, xl: true });
});
afterEach(() => vi.restoreAllMocks());

/** Saved prompts and tool switches (§41). */
describe("saved prompts in the composer", () => {
  it("finds a saved prompt, puts its text in the box and stamps it as used", async () => {
    renderAt("/assistant");
    await userEvent.click(await screen.findByTestId("prompt-library-open"));
    const library = await screen.findByTestId("prompt-library");
    expect(await within(library).findAllByTestId("prompt-choice")).toHaveLength(2);
    await userEvent.type(within(library).getByRole("searchbox", { name: "Search saved prompts" }), "sla");
    await waitFor(() => expect(within(library).getAllByTestId("prompt-choice")).toHaveLength(1));
    await userEvent.click(within(library).getByText("SLA check"));
    expect(screen.getByTestId("assistant-input")).toHaveValue("Which tickets are closest to their SLA?");
    await waitFor(() => expect(libraryState.used).toEqual(["sp-2"]));
  });

  it("says so when nothing matches", async () => {
    renderAt("/assistant");
    await userEvent.click(await screen.findByTestId("prompt-library-open"));
    const library = await screen.findByTestId("prompt-library");
    await within(library).findAllByTestId("prompt-choice");
    await userEvent.type(within(library).getByRole("searchbox", { name: "Search saved prompts" }), "zzz");
    expect(await within(library).findByText("No saved prompt matches.")).toBeInTheDocument();
    expect(within(library).getByTestId("prompt-save-draft")).toBeDisabled();
  });

  it("saves what was typed as a prompt, titled from its first line", async () => {
    renderAt("/assistant");
    await userEvent.type(await screen.findByTestId("assistant-input"), "Draft the monthly board update");
    await userEvent.click(screen.getByTestId("prompt-library-open"));
    await userEvent.click(await screen.findByTestId("prompt-save-draft"));
    expect(await screen.findByText("Save as prompt")).toBeInTheDocument();
    await waitFor(() => expect(screen.getByRole("textbox", { name: "Title" })).toHaveValue("Draft the monthly board update"));
    await userEvent.click(screen.getByTestId("prompt-save"));
    await waitFor(() => expect(libraryState.prompts[0]).toMatchObject({ title: "Draft the monthly board update", text: "Draft the monthly board update" }));
  });

  it("titles a long first line short", () => {
    expect(titleFrom(`${"word ".repeat(20)}\nsecond line`)).toMatch(/…$/);
    expect(titleFrom("Short\nmore")).toBe("Short");
  });
});

describe("the settings drawer's library sections", () => {
  it("switches a Data-mode tool off and on again through the preferences", async () => {
    const saved = savingPreferences();
    renderAt("/assistant?panel=settings");
    const tools = await screen.findByTestId("assistant-tools");
    const search = await within(tools).findByRole("switch", { name: "Search records" });
    expect(search).toBeChecked();
    await userEvent.click(search);
    await waitFor(() => expect(saved.at(-1)).toEqual({ assistant: { tools_off: ["search_records"] } }));
    await waitFor(() => expect(within(tools).getByRole("switch", { name: "Search records" })).not.toBeChecked());
    await userEvent.click(within(tools).getByRole("switch", { name: "Search records" }));
    await waitFor(() => expect(saved.at(-1)).toEqual({ assistant: { tools_off: [] } }));
  });

  it("edits and deletes a saved prompt", async () => {
    renderAt("/assistant?panel=settings");
    const section = await screen.findByTestId("assistant-saved-prompts");
    expect(await within(section).findAllByTestId("saved-prompt")).toHaveLength(2);
    expect(within(section).getByText("Not used yet")).toBeInTheDocument();
    await userEvent.click(within(section).getByRole("button", { name: "Edit Weekly summary" }));
    expect(await screen.findByText("Edit saved prompt")).toBeInTheDocument();
    const text = await screen.findByRole("textbox", { name: "Prompt" });
    await waitFor(() => expect(text).toHaveValue("Summarise what changed this week."));
    await userEvent.type(text, " In bullets.");
    await userEvent.click(screen.getByTestId("prompt-save"));
    await waitFor(() => expect(libraryState.prompts[0]!.text).toBe("Summarise what changed this week. In bullets."));
    await userEvent.click(within(section).getByRole("button", { name: "Delete SLA check" }));
    await userEvent.click(await screen.findByRole("button", { name: "Delete" }));
    await waitFor(() => expect(libraryState.prompts.map((p) => p.id)).toEqual(["sp-1"]));
  });

  it("explains an empty prompt list and a tool list that would not load", async () => {
    libraryState.prompts = [];
    server.use(http.get("/platform/api/assistant/tools", () => HttpResponse.json({ error: "boom", message: "Boom" }, { status: 500 })));
    renderAt("/assistant?panel=settings");
    expect(await screen.findByText(/None yet\. Type a message/)).toBeInTheDocument();
    expect(await screen.findByText("The tools could not be loaded.", {}, { timeout: 4000 })).toBeInTheDocument();
  });
});
