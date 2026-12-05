import { screen, waitFor } from "@testing-library/react";
import userEvent from "@testing-library/user-event";
import { describe, expect, it, vi } from "vitest";

import { renderWithProviders } from "@/test/render";

import { ConfirmAction } from "..";

describe("ConfirmAction", () => {
  it("asks first, then acts, then says it worked", async () => {
    const action = vi.fn().mockResolvedValue(undefined);
    renderWithProviders(
      <ConfirmAction danger title="Delete this view?" description="Anyone it is shared with loses it." action={action} success="View deleted">
        Delete
      </ConfirmAction>,
    );
    await userEvent.click(screen.getByRole("button", { name: "Delete" }));
    expect(screen.getByText("Delete this view?")).toBeInTheDocument();
    expect(screen.getByText("Anyone it is shared with loses it.")).toBeInTheDocument();
    expect(action).not.toHaveBeenCalled();
    // The confirm button carries the action's own label.
    const buttons = screen.getAllByRole("button", { name: "Delete" });
    await userEvent.click(buttons[buttons.length - 1]!);
    expect(action).toHaveBeenCalledTimes(1);
    expect(await screen.findByText("View deleted")).toBeInTheDocument();
  });

  it("does nothing when the question is declined", async () => {
    const action = vi.fn();
    renderWithProviders(<ConfirmAction title="Archive?" okText="Archive it" action={action}>Archive</ConfirmAction>);
    await userEvent.click(screen.getByRole("button", { name: "Archive" }));
    await userEvent.click(screen.getByRole("button", { name: "Cancel" }));
    expect(action).not.toHaveBeenCalled();
  });

  it("stays busy until the work settles, and says why it failed", async () => {
    let fail: (error: Error) => void = () => undefined;
    const action = vi.fn(() => new Promise((_, reject) => { fail = reject; }));
    renderWithProviders(<ConfirmAction skipConfirm action={action} failure="Could not run the job">Run now</ConfirmAction>);
    const button = screen.getByRole("button", { name: "Run now" });
    await userEvent.click(button);
    expect(action).toHaveBeenCalledTimes(1);
    await waitFor(() => expect(button).toHaveClass("ant-btn-loading"));
    fail(new Error("The worker is offline"));
    expect(await screen.findByText("Could not run the job: The worker is offline")).toBeInTheDocument();
    await waitFor(() => expect(button).not.toHaveClass("ant-btn-loading"));
  });

  it("acts without a toast when no success message is given", async () => {
    const action = vi.fn().mockResolvedValue(undefined);
    renderWithProviders(<ConfirmAction skipConfirm action={action}>Refresh</ConfirmAction>);
    await userEvent.click(screen.getByRole("button", { name: "Refresh" }));
    await waitFor(() => expect(action).toHaveBeenCalled());
    expect(document.querySelector(".ant-message-notice")).toBeNull();
  });

  it("names the decline button as told, and leaves the failure to a mutation that reports its own", async () => {
    const action = vi.fn().mockRejectedValue(new Error("nope"));
    renderWithProviders(<ConfirmAction title="Forget these?" cancelText="Keep them" failure={false} action={action}>Forget</ConfirmAction>);
    await userEvent.click(screen.getByRole("button", { name: "Forget" }));
    expect(screen.getByRole("button", { name: "Keep them" })).toBeInTheDocument();
    const buttons = screen.getAllByRole("button", { name: "Forget" });
    await userEvent.click(buttons[buttons.length - 1]!);
    await waitFor(() => expect(action).toHaveBeenCalled());
    await new Promise((resolve) => setTimeout(resolve, 50));
    expect(screen.queryByText(/nope/)).not.toBeInTheDocument();
  });
});
