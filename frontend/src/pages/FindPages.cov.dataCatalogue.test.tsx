import { screen, waitFor, within } from "@testing-library/react";
import userEvent from "@testing-library/user-event";
import { http, HttpResponse } from "msw";
import { Route, Routes, useLocation } from "react-router-dom";
import { describe, expect, it } from "vitest";

import type { Catalog } from "@/api/catalog";
import { renderWithProviders } from "@/test/render";
import { server } from "@/test/server";

import DataCatalogPage from "./DataCatalogPage";

/**
 * The three "find" pages that had no test of their own: global search, the
 * data catalogue and the relationship explorer.
 *
 * Asserted by what a reader can do — type, press keys, follow a connection —
 * and where that takes them, read from the URL, so the assertions survive the
 * pages being restyled.
 */

function Where() {
  const location = useLocation();
  return <output data-testid="where">{`${location.pathname}${location.search}`}</output>;
}

function renderAt(route: string, page: JSX.Element, path: string) {
  return renderWithProviders(
    <>
      <Routes>
        <Route path={path} element={page} />
        <Route path="*" element={null} />
      </Routes>
      <Where />
    </>,
    { route },
  );
}

// ── the data catalogue ───────────────────────────────────────────────────

const catalog: Catalog = {
  total: 2,
  field_count: 3,
  record_count: 120,
  items: [
    {
      key: "device",
      label: "Devices",
      description: "Hardware in the field",
      permission: "records.view",
      record_count: 100,
      default_sort: "-updated_at",
      default_columns: ["name"],
      updated_at: "2026-09-01T10:00:00Z",
      created_at: "2025-01-01T10:00:00Z",
      searchable_fields: ["serial_number"],
      facet_fields: ["status"],
      notes: [{ level: "info", message: "Fewer than half the records carry a value for Notes." }],
      fields: [
        {
          name: "serial_number",
          label: "Serial number",
          kind: "text",
          filterable: true,
          sortable: true,
          searchable: true,
          facet: false,
          choices: [],
          operators: ["eq", "contains"],
          filled: 100,
          completeness: 100,
        },
        {
          name: "status",
          label: "Status",
          kind: "enum",
          filterable: false,
          sortable: false,
          searchable: false,
          facet: true,
          choices: ["ONLINE", "OFFLINE", "DEGRADED", "RETIRED", "LOST"],
          operators: [],
          filled: 20,
          completeness: 20,
        },
      ],
    },
    {
      key: "order",
      label: "Orders",
      description: "What customers bought",
      permission: "records.view",
      record_count: 20,
      default_sort: "-created_at",
      default_columns: ["reference"],
      updated_at: null,
      created_at: null,
      searchable_fields: [],
      facet_fields: [],
      notes: [],
      fields: [
        {
          name: "reference",
          label: "Reference",
          kind: "text",
          filterable: true,
          sortable: true,
          searchable: true,
          facet: false,
          choices: [],
          operators: ["eq"],
          filled: 20,
          completeness: 100,
        },
      ],
    },
  ],
};

describe("the data catalogue", () => {
  it("describes every dataset, its fields and how complete each is", async () => {
    server.use(http.get("/platform/api/catalog/datasets", () => HttpResponse.json(catalog)));
    renderAt("/find/catalog", <DataCatalogPage />, "/find/catalog");

    const list = await screen.findByTestId("catalog");
    expect(within(list).getByText("Devices")).toBeInTheDocument();
    expect(within(list).getByText("Orders")).toBeInTheDocument();
    expect(screen.getByLabelText("Status: 20% of rows have a value")).toBeInTheDocument();
    expect(screen.getByText(/Fewer than half/)).toBeInTheDocument();
    expect(screen.getByText("+1")).toBeInTheDocument();
    expect(screen.getByTestId("explore-device")).toHaveAttribute("href", "/explore?resource=device");
  });

  it("finds the dataset that has a field, and says when nothing has it", async () => {
    const user = userEvent.setup();
    server.use(http.get("/platform/api/catalog/datasets", () => HttpResponse.json(catalog)));
    renderAt("/find/catalog", <DataCatalogPage />, "/find/catalog");
    await screen.findByTestId("catalog");

    const filter = screen.getByLabelText("Filter the catalogue");
    await user.type(filter, "serial");
    await waitFor(() => expect(screen.queryByText("Orders")).not.toBeInTheDocument());
    expect(screen.getByText("Devices")).toBeInTheDocument();

    await user.clear(filter);
    await user.type(filter, "no-such-thing");
    expect(await screen.findByText(/No dataset or field matches/)).toBeInTheDocument();
  });

  it("says when the catalogue cannot be read", async () => {
    server.use(
      http.get("/platform/api/catalog/datasets", () =>
        HttpResponse.json({ error: "internal_error", message: "down" }, { status: 500 }),
      ),
    );
    renderAt("/find/catalog", <DataCatalogPage />, "/find/catalog");
    await waitFor(() => expect(screen.queryByTestId("catalog")).not.toBeInTheDocument());
    expect(await screen.findByRole("alert")).toBeInTheDocument();
  });
});
