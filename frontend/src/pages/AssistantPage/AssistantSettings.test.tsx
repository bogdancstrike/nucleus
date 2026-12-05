import { screen, waitFor, within } from "@testing-library/react";
import userEvent from "@testing-library/user-event";
import { http, HttpResponse } from "msw";
import { Route, Routes, useLocation } from "react-router-dom";
import { beforeEach, describe, expect, it } from "vitest";

import { assistantState, meWithAi, resetAssistant } from "@/test/handlers/assistant";
import { renderWithProviders } from "@/test/render";
import { server } from "@/test/server";

import AssistantPage from ".";

function Where() {
  const location = useLocation();
  return <span data-testid="where">{location.pathname + location.search}</span>;
}

function renderAt(route: string) {
  return renderWithProviders(
    <Routes>
      {["/assistant", "/assistant/:conversationId"].map((path) => (
        <Route key={path} path={path} element={<><AssistantPage /><Where /></>} />
      ))}
    </Routes>,
    { route },
  );
}

beforeEach(() => {
  resetAssistant();
  server.use(meWithAi());
});

describe("the assistant's settings", () => {
  it("open from the address, save each change to the assistant preferences, and Back closes them", async () => {
    const saved: Record<string, unknown>[] = [];
    server.use(http.put("/platform/api/me", async ({ request }) => {
      const body = (await request.json()) as { preferences: Record<string, unknown> };
      saved.push(body.preferences);
      return HttpResponse.json({ preferences: { assistant: { style: "balanced", instructions: "", rich_ui: true, autocompact: true, context_budget: 8000 }, ...body.preferences } });
    }));
    renderAt("/assistant");
    await userEvent.click(await screen.findByTestId("assistant-settings-open"));
    expect(screen.getByTestId("where")).toHaveTextContent("/assistant?panel=settings");
    const drawer = await screen.findByTestId("assistant-settings");
    await userEvent.click(within(drawer).getByRole("switch", { name: "Rich answers" }));
    await waitFor(() => expect(saved.at(-1)).toEqual({ assistant: { rich_ui: false } }));
    await userEvent.click(within(drawer).getByText("16k"));
    await waitFor(() => expect(saved.at(-1)).toEqual({ assistant: { context_budget: 16000 } }));
    const instructions = within(drawer).getByRole("textbox", { name: "Your instructions" });
    await userEvent.type(instructions, "Answer in Romanian.");
    expect(saved.some((patch) => JSON.stringify(patch).includes("Romanian"))).toBe(false);
    await userEvent.click(within(drawer).getByRole("switch", { name: "Summarise long conversations" }));
    await waitFor(() => expect(saved).toContainEqual({ assistant: { instructions: "Answer in Romanian." } }));
    await userEvent.click(within(drawer).getByRole("button", { name: "Close" }));
    await waitFor(() => expect(screen.getByTestId("where")).toHaveTextContent(/^\/assistant$/));
  });

  it("a link straight to the open settings closes by dropping the panel", async () => {
    renderAt("/assistant?panel=settings");
    const drawer = await screen.findByTestId("assistant-settings");
    await userEvent.click(within(drawer).getByRole("button", { name: "Close" }));
    await waitFor(() => expect(screen.getByTestId("where")).toHaveTextContent(/^\/assistant$/));
  });
});

describe("the context meter", () => {
  it("shows how full the context is, explains it, and compacts now", async () => {
    let compacted = 0;
    const base = assistantState.conversations[0]!;
    server.use(
      http.get("/platform/api/assistant/conversations/:id", () => HttpResponse.json({
        ...base, context: compacted ? { used: 1200, system: 900, messages: 300, budget: 8000, compacted: true }
          : { used: 7300, system: 900, messages: 6400, budget: 8000, compacted: false } })),
      http.post("/platform/api/assistant/conversations/:id/compact", () => { compacted += 1; return HttpResponse.json({ id: base.id }); }),
    );
    renderAt(`/assistant/${base.id}`);
    const meter = await screen.findByTestId("assistant-context");
    expect(meter).toHaveTextContent("7.3k / 8.0k");
    expect(meter).toHaveAccessibleName("Context 91% full — details");
    await userEvent.click(meter);
    expect(await screen.findByTestId("assistant-context-detail")).toHaveTextContent("900 for instructions and components, 6,400 for the conversation");
    await userEvent.click(screen.getByTestId("assistant-compact"));
    await waitFor(() => expect(screen.getByTestId("assistant-context")).toHaveTextContent("1.2k / 8.0k"));
    expect(compacted).toBe(1);
  });

  it("reads an older server's context shape", async () => {
    const base = assistantState.conversations[0]!;
    server.use(http.get("/platform/api/assistant/conversations/:id", () =>
      HttpResponse.json({ ...base, context: { tokens: 12000, budget: 16000, compacted: true } })));
    renderAt(`/assistant/${base.id}`);
    expect(await screen.findByTestId("assistant-context")).toHaveTextContent("12k / 16k");
    await userEvent.click(screen.getByTestId("assistant-context"));
    expect(await screen.findByTestId("assistant-context-detail")).toHaveTextContent("Older messages are already summarised");
  });
});
