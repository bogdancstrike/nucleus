import { act, screen, within } from "@testing-library/react";
import userEvent from "@testing-library/user-event";
import { afterEach, beforeEach, describe, expect, it, vi } from "vitest";

import { renderWithProviders } from "@/test/render";

import MaintenancePage from "./MaintenancePage";

describe("the maintenance page preview", () => {
  beforeEach(() => vi.useFakeTimers({ shouldAdvanceTime: true }));
  afterEach(() => vi.useRealTimers());

  it("draws the real boot page, simulates the outage, and shows the recovery", async () => {
    const user = userEvent.setup({ advanceTimers: vi.advanceTimersByTime });
    renderWithProviders(<MaintenancePage />);
    const preview = screen.getByTestId("maintenance-preview");
    expect(within(preview).getByTestId("problem-maintenance")).toBeInTheDocument();
    expect(within(preview).getByTestId("problem-reconnect")).toHaveTextContent("Reconnecting automatically");
    expect(within(preview).getByTestId("problem-detail")).toHaveTextContent("502 Bad Gateway");

    // Down: the minute counts down while quiet pings fail.
    await act(() => vi.advanceTimersByTimeAsync(6_000));
    expect(within(preview).getByTestId("problem-reconnect")).toHaveTextContent(/Next check in 0:5/);

    // Back: the next ping succeeds and the page "reloads".
    await user.click(screen.getByTestId("maintenance-api-up"));
    await act(() => vi.advanceTimersByTimeAsync(6_000));
    expect(await screen.findByTestId("maintenance-reloaded")).toHaveTextContent("would reload now");

    await user.click(screen.getByRole("button", { name: "Run it again" }));
    expect(within(preview).getByTestId("problem-reconnect")).toHaveTextContent("Reconnecting automatically");
  });

  it("compares the other problem pages, without the reconnect panel", async () => {
    const user = userEvent.setup({ advanceTimers: vi.advanceTimersByTime });
    renderWithProviders(<MaintenancePage />);
    await user.click(screen.getByText("Server error"));
    const preview = screen.getByTestId("maintenance-preview");
    expect(within(preview).getByTestId("problem-server")).toBeInTheDocument();
    expect(within(preview).getByTestId("problem-reference")).toBeInTheDocument();
    expect(within(preview).queryByTestId("problem-reconnect")).toBeNull();
    expect(screen.queryByTestId("maintenance-api-up")).toBeNull();
    await user.click(screen.getByText("Maintenance"));
    await user.click(screen.getByTestId("maintenance-restart"));
    expect(within(preview).getByTestId("problem-maintenance")).toBeInTheDocument();
  });
});
