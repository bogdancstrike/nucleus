import { fireEvent, screen, waitFor, within } from "@testing-library/react";
import userEvent from "@testing-library/user-event";
import { Route, Routes, useLocation } from "react-router-dom";
import { Grid } from "antd";
import { afterEach, beforeEach, describe, expect, it, vi } from "vitest";

import { assistantState, meWithAi, resetAssistant } from "@/test/handlers/assistant";
import { libraryState, resetLibrary } from "@/test/handlers/assistantLibrary";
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

const where = () => screen.getByTestId("where");

async function chooseProject(label: string) {
  fireEvent.mouseDown(within(await screen.findByTestId("assistant-project-select")).getByRole("combobox"));
  const options = await screen.findAllByText(label);
  await userEvent.click(options.at(-1)!);
}

async function projectAction(label: string) {
  await userEvent.click(screen.getByTestId("assistant-project-actions"));
  await userEvent.click(await screen.findByText(label));
}

beforeEach(() => {
  resetAssistant();
  resetLibrary();
  server.use(meWithAi());
  // A desktop: the rail and the chat side by side.
  vi.spyOn(Grid, "useBreakpoint").mockReturnValue({ md: true, lg: true, xl: true });
});
afterEach(() => vi.restoreAllMocks());

/** Projects (§41): conversations filed under their own instructions, the rail narrowed to one in the address. */
describe("assistant projects", () => {
  it("narrows the rail to a project, to none, or to all — in the address", async () => {
    assistantState.conversations[0]!.project_id = "p-1";
    renderAt("/assistant");
    expect(await screen.findAllByTestId("assistant-conversation")).toHaveLength(2);
    await chooseProject("Board pack");
    await waitFor(() => expect(where()).toHaveTextContent("/assistant?project=p-1"));
    await waitFor(() => expect(screen.getAllByTestId("assistant-conversation")).toHaveLength(1));
    expect(screen.getByText("Tickets closest to their SLA")).toBeInTheDocument();
    await chooseProject("Not in a project");
    await waitFor(() => expect(where()).toHaveTextContent("/assistant?project=none"));
    await waitFor(() => expect(screen.getByText("Release note")).toBeInTheDocument());
    expect(screen.queryByText("Tickets closest to their SLA")).not.toBeInTheDocument();
  });

  it("makes a project, and files a new chat started in it there", async () => {
    renderAt("/assistant");
    await screen.findAllByTestId("assistant-conversation");
    await projectAction("New project");
    await userEvent.type(await screen.findByRole("textbox", { name: "Project name" }), "Renewals");
    await userEvent.click(screen.getByRole("button", { name: "Make project" }));
    await waitFor(() => expect(where()).toHaveTextContent("/assistant?project=p-2"));
    expect(libraryState.projects.map((p) => p.name)).toContain("Renewals");
    expect(await screen.findByText(/Nothing in this project yet/)).toBeInTheDocument();
    await userEvent.type(screen.getByTestId("assistant-input"), "Which renewals are due?{Enter}");
    await waitFor(() => expect(where().textContent).toMatch(/^\/assistant\/c-3-\w+\?project=p-2$/));
    expect(assistantState.conversations[0]!.project_id).toBe("p-2");
  });

  it("moves a conversation into a project and out again", async () => {
    // The submenu animates open over the closing one; pointer checks would trip on the fade.
    const user = userEvent.setup({ pointerEventsCheck: 0 });
    renderAt("/assistant");
    await user.click(await screen.findByRole("button", { name: "Actions for Release note" }));
    await user.hover(await screen.findByText("Move to project"));
    await user.click(await screen.findByText("Board pack"));
    await waitFor(() => expect(assistantState.conversations[1]!.project_id).toBe("p-1"));
    expect(await screen.findByText("Moved to Board pack")).toBeInTheDocument();
    await user.click(screen.getByRole("button", { name: "Actions for Release note" }));
    await user.hover((await screen.findAllByText("Move to project")).at(-1)!);
    await user.click((await screen.findAllByText("No project")).at(-1)!);
    await waitFor(() => expect(assistantState.conversations[1]!.project_id).toBeNull());
    expect(await screen.findByText("Taken out of its project")).toBeInTheDocument();
  });

  it("edits a project's instructions in a drawer opened from the address, and Back closes it", async () => {
    renderAt("/assistant?project=p-1");
    await userEvent.click(await screen.findByTestId("assistant-project-note"));
    expect(where()).toHaveTextContent("/assistant?project=p-1&panel=project");
    const drawer = await screen.findByTestId("assistant-project-drawer");
    const box = within(drawer).getByRole("textbox", { name: "Project instructions" });
    await waitFor(() => expect(box).toHaveValue("Figures in EUR."));
    await userEvent.clear(box);
    await userEvent.type(box, "Figures in RON.");
    await userEvent.click(within(drawer).getByTestId("project-save"));
    await waitFor(() => expect(libraryState.projects[0]!.instructions).toBe("Figures in RON."));
    await waitFor(() => expect(where()).toHaveTextContent(/^\/assistant\?project=p-1$/));
  });

  it("asks before discarding unsaved instructions", async () => {
    renderAt("/assistant?project=p-1&panel=project");
    const drawer = await screen.findByTestId("assistant-project-drawer");
    await userEvent.type(await within(drawer).findByRole("textbox", { name: "Project instructions" }), " Always.");
    await userEvent.click(within(drawer).getByRole("button", { name: "Cancel" }));
    expect((await screen.findAllByText("Discard your changes?")).length).toBeGreaterThan(0);
    await userEvent.click(await screen.findByRole("button", { name: "Discard" }));
    await waitFor(() => expect(where()).toHaveTextContent(/^\/assistant\?project=p-1$/));
    expect(libraryState.projects[0]!.instructions).toBe("Figures in EUR.");
  });

  it("renames a project, and deletes it keeping its conversations", async () => {
    assistantState.conversations[0]!.project_id = "p-1";
    renderAt("/assistant?project=p-1");
    await screen.findAllByTestId("assistant-conversation");
    await projectAction("Rename");
    const name = await screen.findByRole("textbox", { name: "Project name" });
    await userEvent.clear(name);
    await userEvent.type(name, "Board pack Q4");
    await userEvent.click(screen.getByRole("button", { name: "Rename" }));
    await waitFor(() => expect(libraryState.projects[0]!.name).toBe("Board pack Q4"));
    await projectAction("Delete project");
    await userEvent.click(await screen.findByRole("button", { name: "Delete" }));
    await waitFor(() => expect(where()).toHaveTextContent(/^\/assistant$/));
    expect(libraryState.projects).toHaveLength(0);
    expect(assistantState.conversations[0]!.project_id).toBeNull();
    expect(await screen.findByText(/1 conversation moved out of it/)).toBeInTheDocument();
  });
});
