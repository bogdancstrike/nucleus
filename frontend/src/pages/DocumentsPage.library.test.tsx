import { fireEvent, screen, waitFor, within } from "@testing-library/react";
import userEvent from "@testing-library/user-event";
import { Grid } from "antd";
import { http, HttpResponse } from "msw";
import { Route, Routes } from "react-router-dom";
import { afterEach, beforeEach, describe, expect, it, vi } from "vitest";

import { CommandProvider } from "@/commands/CommandContext";
import DocumentsPage from "@/pages/DocumentsPage";
import { resetFiles } from "@/test/handlers";
import { knowledgeDocument, knowledgeFlags, knowledgeState, resetKnowledge } from "@/test/handlers/knowledge";
import { renderWithProviders } from "@/test/render";
import { server } from "@/test/server";

/**
 * Managing a library (§44): the overview's counts lead to what needs a look,
 * documents filter by where their reading stands and move between
 * collections (with their passages; a file already there is refused), and a
 * question can be put to several collections at once, each source naming its own.
 */
function render(route = "/ai/documents") {
  return renderWithProviders(
    <CommandProvider>
      <Routes>
        <Route path="/ai/documents" element={<DocumentsPage />} />
      </Routes>
    </CommandProvider>,
    { route },
  );
}

/** The second collection, made editable and given a document that has been read. */
function secondCollectionReady() {
  const second = knowledgeState.collections[1]!;
  second.can_edit = true;
  second.documents = [knowledgeDocument({ id: "kd-9", name: "Runbook.pdf", collection_id: "kc-2" })];
  second.counts = { ...second.counts, documents: 1, ready: 1 };
}

beforeEach(() => {
  resetKnowledge();
  resetFiles();
  knowledgeFlags.askStatus = 200;
  vi.spyOn(Grid, "useBreakpoint").mockReturnValue({ md: true, lg: true, xl: true });
});
afterEach(() => vi.restoreAllMocks());

describe("the documents library", () => {
  it("opens a collection straight on its failures from the overview", async () => {
    render();
    await userEvent.click(await screen.findByTestId("library-card-failed"));
    const rows = await screen.findAllByTestId("document-row");
    expect(rows).toHaveLength(1);
    expect(rows[0]).toHaveAttribute("data-status", "FAILED");
    expect(screen.getByTestId("document-error")).toHaveTextContent("converter is not available");
  });

  it("filters documents by where their reading stands", async () => {
    render("/ai/documents?collection=kc-1");
    expect(await screen.findAllByTestId("document-row")).toHaveLength(3);
    const filter = screen.getByTestId("documents-status");
    await userEvent.click(within(filter).getByText("Ready · 2"));
    await waitFor(() => expect(screen.getAllByTestId("document-row")).toHaveLength(2));
    await userEvent.click(within(filter).getByText("All · 3"));
    await waitFor(() => expect(screen.getAllByTestId("document-row")).toHaveLength(3));
  });

  it("explains what the page is for when there are no collections at all", async () => {
    knowledgeState.collections = [];
    render();
    const library = await screen.findByTestId("library-overview");
    expect(await within(library).findByText("No collections yet")).toBeInTheDocument();
    expect(within(library).getByText("Make a collection")).toBeInTheDocument();
  });

  it("moves a document to another collection", async () => {
    secondCollectionReady();
    render("/ai/documents?collection=kc-1");
    await userEvent.click(await screen.findByRole("button", { name: "Move Employee Handbook.pdf" }));
    fireEvent.mouseDown(within(await screen.findByTestId("move-target")).getByRole("combobox"));
    await userEvent.click(await screen.findByTitle("Support knowledge base"));
    await userEvent.click(screen.getByTestId("move-confirm"));
    await waitFor(() =>
      expect(knowledgeState.collections[0]!.documents.map((d) => d.id)).not.toContain("kd-1"),
    );
    expect(knowledgeState.collections[1]!.documents).toHaveLength(2);
  });

  it("puts a question to several collections, and says which one each source came from", async () => {
    secondCollectionReady();
    const asked: unknown[] = [];
    server.use(
      http.post("/platform/api/knowledge/ask", async ({ request }) => {
        const body = (await request.json()) as { collection_id: string; collection_ids: string[]; question: string };
        asked.push(body);
        const [first, second] = knowledgeState.answers[0]!.citations;
        const answer = {
          ...knowledgeState.answers[0]!, id: "kq-scoped", thread_id: "kt-new",
          collection_id: body.collection_id, collection_ids: body.collection_ids, question: body.question,
          citations: [{ ...first!, collection_id: "kc-1" }, ...(second ? [{ ...second, collection_id: "kc-2" }] : [{ ...first!, n: 2, chunk_id: "x-2", collection_id: "kc-2" }])],
        };
        knowledgeState.answers.push(answer);
        return HttpResponse.json(answer);
      }),
    );
    render("/ai/documents?collection=kc-1&tab=ask");
    fireEvent.mouseDown(within(await screen.findByTestId("ask-scope-select")).getByRole("combobox"));
    await userEvent.click(await screen.findByTitle("Support knowledge base"));
    await userEvent.type(screen.getByTestId("ask-input"), "Who is on call?");
    await userEvent.click(screen.getByTestId("ask-send"));
    const labels = await screen.findAllByTestId("answer-source-collection");
    expect(labels.map((label) => label.textContent)).toEqual(["Company policies", "Support knowledge base"]);
    expect(asked[0]).toMatchObject({ collection_id: "kc-1", collection_ids: ["kc-1", "kc-2"] });
    expect(screen.queryByTestId("answer-narrowed")).not.toBeInTheDocument();
  });

  it("says so, and moves nothing, when the other collection already has the file", async () => {
    secondCollectionReady();
    knowledgeState.collections[1]!.documents.push(knowledgeDocument({ id: "kd-twin", name: "Employee Handbook.pdf", collection_id: "kc-2" }));
    knowledgeState.collections[1]!.documents.at(-1)!.file.id = knowledgeState.collections[0]!.documents.find((d) => d.id === "kd-1")!.file.id;
    render("/ai/documents?collection=kc-1");
    await userEvent.click(await screen.findByRole("button", { name: "Move Employee Handbook.pdf" }));
    fireEvent.mouseDown(within(await screen.findByTestId("move-target")).getByRole("combobox"));
    await userEvent.click(await screen.findByTitle("Support knowledge base"));
    await userEvent.click(screen.getByTestId("move-confirm"));
    const conflict = await screen.findByTestId("move-conflict");
    expect(conflict).toHaveTextContent("Support knowledge base already has this document.");
    expect(within(conflict).getByRole("link", { name: "Open Support knowledge base" })).toHaveAttribute("href", "/ai/documents?collection=kc-2");
    expect(knowledgeState.collections[0]!.documents.map((d) => d.id)).toContain("kd-1");
  });

  it("draws the answer's citations as buttons that open the passage", async () => {
    render("/ai/documents?collection=kc-1&tab=ask&thread=kt-1");
    const answer = await screen.findByTestId("answer");
    const cite = within(answer).getAllByTestId("answer-cite")[0]!;
    expect(cite).toHaveAccessibleName(/Source 1: Employee Handbook.pdf, page 2/);
    expect(within(answer).getAllByText("Open at page 2").length).toBeGreaterThan(0);
  });
});
