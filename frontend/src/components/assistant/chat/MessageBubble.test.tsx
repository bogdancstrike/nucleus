import { render, screen } from "@testing-library/react";
import userEvent from "@testing-library/user-event";
import { MemoryRouter } from "react-router-dom";
import { describe, expect, it, vi } from "vitest";

import type { AssistantMessage } from "@/api/assistant";

import { MessageBubble } from "./MessageBubble";

const base: AssistantMessage = {
  id: "m", conversation_id: "c", role: "assistant", content: "Hello", mode: "general", status: "complete",
  citations: [], steps: [], model: "m", usage: { prompt_tokens: 3, completion_tokens: 4, total_tokens: 7 },
  latency_ms: 1, error: null, created_at: "2026-12-05T10:00:00Z",
};

const draw = (message: AssistantMessage, extra: Partial<Parameters<typeof MessageBubble>[0]> = {}) =>
  render(<MemoryRouter><MessageBubble message={message} onCopy={vi.fn()} {...extra} /></MemoryRouter>);

describe("a message in the thread", () => {
  it("shows a compacted history as a divider with the summary inside", async () => {
    draw({ ...base, role: "summary", content: "- They discussed **orders**.",
      steps: [{ name: "compact", arguments: {}, summary: "Summarised 8 earlier messages" }] });
    const divider = screen.getByTestId("assistant-summary");
    expect(divider).toHaveTextContent("Summarised 8 earlier messages");
    expect(screen.queryByTestId("assistant-message")).toBeNull();
    await userEvent.click(screen.getByText(/Summarised 8 earlier messages/));
    expect(divider).toHaveAttribute("open");
  });

  it("falls back to a generic label, and draws user and assistant bubbles as before", () => {
    const { unmount } = draw({ ...base, role: "summary", content: "x" });
    expect(screen.getByTestId("assistant-summary")).toHaveTextContent("Earlier messages summarised");
    unmount();
    draw({ ...base, role: "user", content: "Hi there" });
    expect(screen.getByTestId("assistant-message-user")).toHaveTextContent("Hi there");
  });

  it("an assistant answer carries steps, errors, usage and actions", async () => {
    const onRegenerate = vi.fn();
    draw({ ...base, status: "error", error: "Model down", steps: [{ name: "t", arguments: {}, summary: "Looked up orders" }] }, { onRegenerate });
    expect(screen.getByText("Used 1 lookup")).toBeInTheDocument();
    expect(screen.getByText("Model down")).toBeInTheDocument();
    expect(screen.getByText("7 tokens")).toBeInTheDocument();
    await userEvent.click(screen.getByTestId("assistant-regenerate"));
    expect(onRegenerate).toHaveBeenCalled();
  });
});
