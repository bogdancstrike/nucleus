import { screen, waitFor, within } from "@testing-library/react";
import userEvent from "@testing-library/user-event";
import { Route, Routes, useLocation } from "react-router-dom";
import { afterEach, describe, expect, it } from "vitest";

import { CommandProvider } from "@/commands/CommandContext";
import ReportBuilderPage from "@/pages/ReportBuilderPage";
import ReportsPage from "@/pages/ReportsPage";
import {
  renderedDocuments,
  resetDashboards,
  resetReports,
  savedDocuments
} from "@/test/handlers";
import { renderWithProviders } from "@/test/render";

/**
 * Saved reports and the builder (§28).
 *
 * The two claims worth testing are the ones a screenshot cannot show: that a
 * report's answer comes from the shared analysis compiler with the stored
 * definition as its input, and that what gets saved is exactly what was
 * previewed.
 */
function Address() {
  const location = useLocation();
  return <span data-testid="address">{location.pathname + location.search}</span>;
}

function render(route: string) {
  return renderWithProviders(
    <CommandProvider>
      <Address />
      <Routes>
        <Route path="/reports" element={<ReportsPage />} />
        <Route path="/reports/builder" element={<ReportBuilderPage />} />
      </Routes>
    </CommandProvider>,
    { route },
  );
}

afterEach(() => {
  resetReports();
  resetDashboards();
});

describe("the report builder — a document, not a chart", () => {
  /**
   * The page and `/charts/builder` used to be the same screen with two names.
   * What is asserted here is the difference: a document is a *page* — blocks
   * in an order, on paper with a header and a footer — and it exports as a
   * file. The question it draws is still owned by the chart builder, and a
   * report block only names one.
   */
  it("opens on the documents somebody composed, not on a dataset picker", async () => {
    render("/reports/builder");
    const gallery = await screen.findByTestId("document-gallery");
    expect(within(gallery).getByText("Quarterly review")).toBeInTheDocument();
    // Somebody else's, which a reader may open and copy but not change.
    expect(within(gallery).getByText("Board pack")).toBeInTheDocument();
  });

  it("composes a page out of blocks, and previews it as paper", async () => {
    const user = userEvent.setup();
    render("/reports/builder?doc=doc-1");

    const paper = await screen.findByTestId("document-paper");
    // The starter blocks are drawn on the page itself, not merely listed.
    expect(within(paper).getByText("Summary")).toBeInTheDocument();
    expect(within(paper).getByText("What this report covers.")).toBeInTheDocument();

    await user.click(screen.getByTestId("add-block"));
    await user.click(await screen.findByRole("menuitem", { name: /A saved report/ }));

    // The new block is in the outline, on the page, and selected — so the rail
    // is already showing the one question it needs answering.
    expect(await screen.findByTestId("outline-b3")).toBeInTheDocument();
    expect(screen.getByRole("combobox", { name: "Report" })).toBeInTheDocument();
  });

  it("saves the blocks and the paper together, because they are one document", async () => {
    const user = userEvent.setup();
    render("/reports/builder?doc=doc-1");
    await screen.findByTestId("document-paper");

    // Nothing has changed yet, so there is nothing to save.
    expect(screen.getByTestId("save-document")).toBeDisabled();

    await user.click(screen.getByLabelText("Number the pages"));
    await waitFor(() => expect(screen.getByTestId("save-document")).toBeEnabled());
    await user.click(screen.getByTestId("save-document"));

    await waitFor(() => {
      const stored = savedDocuments.find((item) => item["id"] === "doc-1");
      expect((stored?.["page"] as { page_numbers: boolean }).page_numbers).toBe(false);
    });
  });

  it("exports the document, carrying the charts the browser drew", async () => {
    const user = userEvent.setup();
    render("/reports/builder?doc=doc-1");
    await screen.findByTestId("document-paper");

    await user.click(screen.getByTestId("export-pdf"));

    await waitFor(() => expect(renderedDocuments).toHaveLength(1));
    // The format is the request's; the images map is present even when empty,
    // because a document of prose has no charts to capture and that is not an
    // error — the server renders every data block's numbers instead.
    expect(renderedDocuments[0]).toMatchObject({ format: "pdf" });
    expect(renderedDocuments[0]).toHaveProperty("images");
  });

  // Given room: it draws a real chart from the catalogue twice, which is
  // seconds of ECharts under jsdom and past the default when the whole suite
  // shares the machine.
  it("asks a chart block its own question, out of the analysis catalogue", { timeout: 45_000 }, async () => {
    const user = userEvent.setup({ delay: null });
    render("/reports/builder?doc=doc-1");
    await screen.findByTestId("document-paper");

    await user.click(screen.getByTestId("add-block"));
    await user.click(await screen.findByRole("menuitem", { name: /Chart/ }));

    // The rail asks the four things the chart builder asks, in its words —
    // and it asks them here rather than sending somebody to another screen to
    // save a report first, which is what a REPORT block requires.
    const dataset = await screen.findByRole("combobox", { name: "Dataset" });
    await user.click(dataset);
    await user.click(await screen.findByTitle("Orders"));

    const groupBy = screen.getByRole("combobox", { name: "Group by" });
    await user.click(groupBy);
    await user.click(await screen.findByTitle("Channel"));

    // A question is enough to draw one: the block goes from "nothing to group
    // by" to a picture without anything being saved anywhere.
    await waitFor(() =>
      expect(screen.queryByText("Nothing to group by yet")).not.toBeInTheDocument(),
    );

    await user.click(screen.getByTestId("save-document"));
    await waitFor(() => {
      const stored = savedDocuments.find((item) => item["id"] === "doc-1");
      const blocks = stored?.["blocks"] as Record<string, unknown>[];
      expect(blocks.at(-1)).toMatchObject({
        kind: "CHART",
        entity: "order",
        dimension: "channel",
        aggregation: "count",
      });
    });
  });

  it("offers only the shapes the question can actually feed", async () => {
    const user = userEvent.setup();
    render("/reports/builder?doc=doc-1");
    await screen.findByTestId("document-paper");

    await user.click(screen.getByTestId("add-block"));
    await user.click(await screen.findByRole("menuitem", { name: /Chart/ }));

    await user.click(await screen.findByRole("combobox", { name: "Dataset" }));
    await user.click(await screen.findByTitle("Orders"));
    await user.click(screen.getByRole("combobox", { name: "Group by" }));
    await user.click(await screen.findByTitle("Channel"));

    const strip = await screen.findByLabelText("Visualization");
    // A category can be a bar or a pie. It cannot be a line: a line of
    // categories implies an order the categories do not have, so the kind is
    // not offered rather than being offered and silently ignored.
    expect(within(strip).getByTitle("bar")).toBeInTheDocument();
    expect(within(strip).getByTitle("pie")).toBeInTheDocument();
    expect(within(strip).queryByTitle("line")).not.toBeInTheDocument();
  });

  it("composes a whole draft from a dataset, rather than opening on a blank page", async () => {
    const user = userEvent.setup();
    render("/reports/builder");
    await screen.findByTestId("document-gallery");

    await user.click(screen.getByTestId("compose-document"));
    // It says what it will produce before it produces it.
    expect(await screen.findByText(/A draft about orders/)).toBeInTheDocument();
    await user.click(screen.getByRole("button", { name: "Compose it" }));

    // What comes back is opened, and it is a page of ordinary blocks — not a
    // preview of something that has to be accepted.
    const paper = await screen.findByTestId("document-paper");
    expect(within(paper).getByText("Orders")).toBeInTheDocument();
    await waitFor(() => expect(screen.getByTestId("outline-b4")).toBeInTheDocument());
    // Including the chart, which is editable the way a hand-placed one is.
    await user.click(screen.getByRole("button", { name: /Orders by channel/ }));
    expect(await screen.findByRole("combobox", { name: "Group by" })).toBeInTheDocument();
  });

  it("offers a copy rather than an edit on somebody else's document", async () => {
    render("/reports/builder?doc=doc-2");
    await screen.findByTestId("document-paper");

    // Read-only says so, and says what to do about it — rather than showing
    // controls that refuse (§76).
    expect(screen.getByText("This document is read-only for you")).toBeInTheDocument();
    expect(screen.queryByTestId("save-document")).not.toBeInTheDocument();
    // Addressed by test id: the icon contributes its own label, so the
    // accessible name reads "copy Make a copy" — the trap the export control
    // documents.
    expect(screen.getByTestId("copy-document")).toBeInTheDocument();
  });
});
