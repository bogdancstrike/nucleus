import { screen } from "@testing-library/react";
import userEvent from "@testing-library/user-event";
import { describe, expect, it, vi } from "vitest";

import { ApiError } from "@/api/client";
import { renderWithProviders } from "@/test/render";

import { isEmptyAnswer, QueryBoundary } from "..";

type Q = Parameters<typeof QueryBoundary<string[]>>[0]["query"];
const query = (patch: Partial<Q>): Q => ({ data: undefined, error: null, isPending: false, isError: false, isFetching: false, refetch: vi.fn(), ...patch });
const failure = (status: number) => new ApiError(status, { message: "It broke", correlation_id: "c-1" } as never, "c-1");

describe("QueryBoundary", () => {
  it("draws a skeleton while the first answer is on its way, or the loading it is given", () => {
    const { rerender } = renderWithProviders(<QueryBoundary query={query({ isPending: true })}>{() => "content"}</QueryBoundary>);
    expect(screen.getByTestId("query-loading")).toBeInTheDocument();
    rerender(<QueryBoundary query={query({ isPending: true })} loading={<span>custom loading</span>}>{() => "content"}</QueryBoundary>);
    expect(screen.getByText("custom loading")).toBeInTheDocument();
  });

  it("draws the failure with a retry that refetches", async () => {
    const q = query({ isError: true, error: failure(500) });
    renderWithProviders(<QueryBoundary query={q} errorTitles={{ failed: "The jobs could not be loaded" }}>{() => "content"}</QueryBoundary>);
    expect(screen.getByText("The jobs could not be loaded")).toBeInTheDocument();
    await userEvent.click(screen.getByRole("button", { name: /retry|try again/i }));
    expect(q.refetch).toHaveBeenCalled();
    expect(screen.queryByText("content")).not.toBeInTheDocument();
  });

  it("draws the empty state for an empty answer — the default one, or the one it is given", () => {
    const { rerender } = renderWithProviders(<QueryBoundary query={query({ data: [] })}>{() => "content"}</QueryBoundary>);
    expect(screen.getByText("Nothing here yet")).toBeInTheDocument();
    rerender(<QueryBoundary query={query({ data: [] })} empty={<span>No jobs have run</span>}>{() => "content"}</QueryBoundary>);
    expect(screen.getByText("No jobs have run")).toBeInTheDocument();
  });

  it("draws the content when told an empty answer is still content, or by its own test of emptiness", () => {
    const { rerender } = renderWithProviders(<QueryBoundary query={query({ data: [] })} empty={false}>{(rows) => `rows: ${rows.length}`}</QueryBoundary>);
    expect(screen.getByText("rows: 0")).toBeInTheDocument();
    rerender(<QueryBoundary query={query({ data: ["a"] })} isEmpty={(rows) => rows[0] === "a"}>{() => "content"}</QueryBoundary>);
    expect(screen.getByText("Nothing here yet")).toBeInTheDocument();
  });

  it("draws the content with its answer", () => {
    renderWithProviders(<QueryBoundary query={query({ data: ["a", "b"] })}>{(rows) => rows.join(", ")}</QueryBoundary>);
    expect(screen.getByText("a, b")).toBeInTheDocument();
  });

  it("keeps the answer on screen when a refresh fails, with the failure above it", () => {
    const { rerender } = renderWithProviders(<QueryBoundary query={query({ data: ["kept"], isError: true, error: failure(500) })}>{(rows) => rows[0]}</QueryBoundary>);
    expect(screen.getByText("kept")).toBeInTheDocument();
    expect(screen.getByRole("alert")).toBeInTheDocument();
    rerender(<QueryBoundary query={query({ data: [], isError: true, error: failure(500) })}>{(rows) => rows[0]}</QueryBoundary>);
    expect(screen.getByText("Nothing here yet")).toBeInTheDocument();
    expect(screen.getByRole("alert")).toBeInTheDocument();
  });

  it("offers no retry for a refusal, which asking again will not change", () => {
    renderWithProviders(<QueryBoundary query={query({ isError: true, error: failure(403) })}>{() => "content"}</QueryBoundary>);
    expect(screen.queryByRole("button", { name: /retry|try again/i })).not.toBeInTheDocument();
  });
});

describe("isEmptyAnswer", () => {
  it("is nothing for no answer, an empty list or an empty page, and something otherwise", () => {
    expect(isEmptyAnswer(undefined)).toBe(true);
    expect(isEmptyAnswer(null)).toBe(true);
    expect(isEmptyAnswer([])).toBe(true);
    expect(isEmptyAnswer({ items: [], total: 0 })).toBe(true);
    expect(isEmptyAnswer({ items: [1] })).toBe(false);
    expect(isEmptyAnswer({ count: 0 })).toBe(false);
    expect(isEmptyAnswer(0)).toBe(false);
  });
});
