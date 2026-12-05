import { screen, waitFor } from "@testing-library/react";
import userEvent from "@testing-library/user-event";
import { Form, Input } from "antd";
import { useState } from "react";
import { describe, expect, it, vi } from "vitest";

import { ApiError } from "@/api/client";
import { renderWithProviders } from "@/test/render";

import { FormDrawer } from "..";

interface Ticket { title: string; link?: string }

function Harness({ onSubmit, initial }: { onSubmit: (v: Ticket) => Promise<unknown>; initial?: Partial<Ticket> }) {
  const [open, setOpen] = useState(true);
  return (
    <>
      <span data-testid="open">{String(open)}</span>
      <button onClick={() => setOpen(true)}>reopen</button>
      <FormDrawer<Ticket> open={open} onClose={() => setOpen(false)} title="New ticket" what="ticket" initialValues={initial} onSubmit={onSubmit} success="Ticket saved" submitText="Create">
        <Form.Item name="title" label="Title" rules={[{ required: true, message: "A title is needed" }]}>
          <Input />
        </Form.Item>
        <Form.Item name="link" label="Link">
          <Input />
        </Form.Item>
      </FormDrawer>
    </>
  );
}

const refusal = (details: Record<string, unknown>) => new ApiError(400, { message: "That link is not safe", details } as never, "c-3");

describe("FormDrawer", () => {
  it("opens with its initial values, saves, says so, and closes without asking", async () => {
    const onSubmit = vi.fn().mockResolvedValue(undefined);
    renderWithProviders(<Harness onSubmit={onSubmit} initial={{ title: "Printer on fire" }} />);
    expect(await screen.findByLabelText(/Title/)).toHaveValue("Printer on fire");
    await userEvent.type(screen.getByLabelText(/Title/), "!");
    await userEvent.click(screen.getByRole("button", { name: "Create" }));
    await waitFor(() => expect(onSubmit).toHaveBeenCalledWith(expect.objectContaining({ title: "Printer on fire!" })));
    expect(await screen.findByText("Ticket saved")).toBeInTheDocument();
    await waitFor(() => expect(screen.getByTestId("open")).toHaveTextContent("false"));
    expect(screen.queryByText("Discard your changes?")).not.toBeInTheDocument();
  });

  it("does not send a form that fails its own rules", async () => {
    const onSubmit = vi.fn();
    renderWithProviders(<Harness onSubmit={onSubmit} />);
    await userEvent.click(await screen.findByRole("button", { name: "Create" }));
    expect(await screen.findByText("A title is needed")).toBeInTheDocument();
    expect(onSubmit).not.toHaveBeenCalled();
  });

  it("puts the server's refusal on the field it names, and stays open", async () => {
    const onSubmit = vi.fn().mockRejectedValue(refusal({ field: "ticket.link" }));
    renderWithProviders(<Harness onSubmit={onSubmit} initial={{ title: "x", link: "javascript:alert(1)" }} />);
    await userEvent.click(await screen.findByRole("button", { name: "Create" }));
    expect(await screen.findByText("That link is not safe")).toBeInTheDocument();
    expect(screen.getByLabelText(/Link/).closest(".ant-form-item")).toHaveClass("ant-form-item-has-error");
    expect(screen.getByTestId("open")).toHaveTextContent("true");
  });

  it("shows a refusal that names no field as a toast", async () => {
    const onSubmit = vi.fn().mockRejectedValue(refusal({}));
    renderWithProviders(<Harness onSubmit={onSubmit} initial={{ title: "x" }} />);
    await userEvent.click(await screen.findByRole("button", { name: "Create" }));
    expect(await screen.findByText(/That link is not safe · c-3/)).toBeInTheDocument();
  });

  it("asks before discarding edits, and closes at once when there are none", async () => {
    renderWithProviders(<Harness onSubmit={vi.fn()} />);
    await userEvent.click(await screen.findByRole("button", { name: "Cancel" }));
    await waitFor(() => expect(screen.getByTestId("open")).toHaveTextContent("false"));

    await userEvent.click(screen.getByText("reopen"));
    await userEvent.type(await screen.findByLabelText(/Title/), "half typed");
    await userEvent.click(screen.getByRole("button", { name: "Cancel" }));
    expect((await screen.findAllByText("Discard your changes?")).length).toBeGreaterThan(0);
    await userEvent.click(screen.getByRole("button", { name: "Keep editing" }));
    expect(screen.getByTestId("open")).toHaveTextContent("true");
    await userEvent.click(screen.getByRole("button", { name: "Close" }));
    await userEvent.click(await screen.findByRole("button", { name: "Discard" }));
    await waitFor(() => expect(screen.getByTestId("open")).toHaveTextContent("false"));
  });
});
