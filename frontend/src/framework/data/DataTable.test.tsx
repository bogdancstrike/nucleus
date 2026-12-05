import { screen, waitFor } from "@testing-library/react";
import userEvent from "@testing-library/user-event";
import { useLocation } from "react-router-dom";
import { describe, expect, it, vi } from "vitest";

import { ApiError } from "@/api/client";
import { renderWithProviders } from "@/test/render";

import { DataTable, useTableState, type PageOf, type TableState } from "..";

interface Job { id: string; name: string; runs: number }
const rows: Job[] = Array.from({ length: 3 }, (_, i) => ({ id: `j${i}`, name: `Job ${i}`, runs: i }));
const page = (items: Job[], total = items.length): PageOf<Job> => ({ items, total });
const query = (patch = {}) => ({ data: page(rows, 45), isPending: false, isFetching: false, isError: false, error: null, refetch: vi.fn(), ...patch });
const columns = [
  { title: "Name", dataIndex: "name", sorter: true },
  { title: "Runs", dataIndex: "runs", key: "runs", sorter: true },
  { title: "Id", dataIndex: "id" },
];
const state: TableState = { page: 1, pageSize: 20, sort: null, order: null };

describe("DataTable", () => {
  it("draws the page's rows and asks for a sort by the column's key, showing the current one", async () => {
    const onStateChange = vi.fn();
    const { rerender } = renderWithProviders(
      <DataTable<Job> rowKey="id" columns={columns} query={query()} state={state} onStateChange={onStateChange} card={(job) => ({ title: job.name })} />,
    );
    expect(screen.getByText("Job 2")).toBeInTheDocument();
    await userEvent.click(screen.getByText("Runs"));
    expect(onStateChange).toHaveBeenLastCalledWith({ sort: "runs", order: "asc" });
    rerender(
      <DataTable<Job> rowKey="id" columns={columns} query={query()} state={{ ...state, sort: "name", order: "desc" }} onStateChange={onStateChange} card={(job) => ({ title: job.name })} />,
    );
    expect(screen.getByText("Name").closest("th")).toHaveAttribute("aria-sort", "descending");
    await userEvent.click(screen.getByText("Name"));
    // descending → cleared
    expect(onStateChange).toHaveBeenLastCalledWith({ sort: null, order: null });
  });

  it("asks for another page and another page size", async () => {
    const onStateChange = vi.fn();
    renderWithProviders(<DataTable<Job> rowKey="id" columns={columns} query={query()} state={state} onStateChange={onStateChange} card={(job) => ({ title: job.name })} />);
    await userEvent.click(screen.getByTitle("2"));
    expect(onStateChange).toHaveBeenLastCalledWith({ page: 2 });
    await userEvent.click(document.querySelector(".ant-pagination-options .ant-select-selector")!);
    await userEvent.click(await screen.findByTitle("50 / page"));
    expect(onStateChange).toHaveBeenLastCalledWith({ pageSize: 50 });
  });

  it("tells nothing-yet from nothing-matches, and takes its own empty state", () => {
    const empty = query({ data: page([], 0) });
    const { rerender } = renderWithProviders(<DataTable<Job> rowKey="id" columns={columns} query={empty} state={state} onStateChange={vi.fn()} card={(job) => ({ title: job.name })} />);
    expect(screen.getByText("Nothing here yet")).toBeInTheDocument();
    rerender(<DataTable<Job> rowKey="id" columns={columns} query={empty} filtered state={state} onStateChange={vi.fn()} card={(job) => ({ title: job.name })} />);
    expect(screen.getByText("Nothing matches these filters")).toBeInTheDocument();
    rerender(<DataTable<Job> rowKey="id" columns={columns} query={empty} empty={<span>No jobs ran</span>} state={state} onStateChange={vi.fn()} card={(job) => ({ title: job.name })} />);
    expect(screen.getByText("No jobs ran")).toBeInTheDocument();
  });

  it("is the failure when there are no rows, and keeps the rows with the failure above when there are", async () => {
    const error = new ApiError(500, { message: "Down" } as never, "c-2");
    const failed = query({ data: undefined, isError: true, error });
    const { rerender } = renderWithProviders(<DataTable<Job> rowKey="id" columns={columns} query={failed} state={state} onStateChange={vi.fn()} card={(job) => ({ title: job.name })} />);
    expect(screen.queryByRole("table")).not.toBeInTheDocument();
    await userEvent.click(screen.getByRole("button", { name: "Retry" }));
    expect(failed.refetch).toHaveBeenCalled();
    rerender(<DataTable<Job> rowKey="id" columns={columns} query={query({ isError: true, error })} state={state} onStateChange={vi.fn()} card={(job) => ({ title: job.name })} />);
    expect(screen.getByRole("table")).toBeInTheDocument();
    expect(screen.getByRole("alert")).toBeInTheDocument();
  });

  it("is small in the compact density unless told a size", () => {
    window.localStorage.setItem("nucleus.density", "compact");
    renderWithProviders(<DataTable<Job> rowKey="id" columns={columns} query={query()} state={state} onStateChange={vi.fn()} card={(job) => ({ title: job.name })} />);
    expect(document.querySelector(".ant-table-small")).not.toBeNull();
    window.localStorage.setItem("nucleus.density", "middle");
  });
});

function Address() {
  const location = useLocation();
  return <span data-testid="address">{location.search}</span>;
}

function Paged({ prefix }: { prefix?: string }) {
  const [table, set] = useTableState({ pageSize: 20, prefix });
  return (
    <>
      <Address />
      <span data-testid="state">{JSON.stringify(table)}</span>
      <button onClick={() => set({ page: 3 })}>page 3</button>
      <button onClick={() => set({ sort: "name", order: "desc" })}>sort</button>
      <button onClick={() => set({ pageSize: 50 })}>size 50</button>
      <button onClick={() => set({ pageSize: 20, page: 1 })}>defaults</button>
    </>
  );
}

describe("useTableState", () => {
  it("reads the address, ignoring nonsense", () => {
    renderWithProviders(<Paged />, { route: "/jobs?page=4&size=abc&sort=runs&order=sideways" });
    expect(JSON.parse(screen.getByTestId("state").textContent!)).toEqual({ page: 4, pageSize: 20, sort: "runs", order: null });
  });

  it("writes pages, goes back to page one on a new sort or size, and leaves defaults out of the address", async () => {
    renderWithProviders(<Paged />, { route: "/jobs?q=x" });
    await userEvent.click(screen.getByText("page 3"));
    expect(screen.getByTestId("address")).toHaveTextContent("?q=x&page=3");
    await userEvent.click(screen.getByText("sort"));
    expect(screen.getByTestId("address")).toHaveTextContent("?q=x&sort=name&order=desc");
    await userEvent.click(screen.getByText("page 3"));
    await userEvent.click(screen.getByText("size 50"));
    expect(screen.getByTestId("address").textContent).not.toContain("page=");
    expect(screen.getByTestId("address")).toHaveTextContent("size=50");
    await userEvent.click(screen.getByText("defaults"));
    expect(screen.getByTestId("address").textContent).not.toContain("size=");
  });

  it("keeps two tables on one page apart with a prefix", async () => {
    renderWithProviders(<Paged prefix="jobs." />, { route: "/admin" });
    await userEvent.click(screen.getByText("page 3"));
    await waitFor(() => expect(screen.getByTestId("address")).toHaveTextContent("?jobs.page=3"));
  });
});
