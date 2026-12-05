import { render, screen, waitFor, within } from "@testing-library/react";
import userEvent from "@testing-library/user-event";
import { MemoryRouter } from "react-router-dom";
import { describe, expect, it, vi } from "vitest";

import { AppearanceProvider } from "@/theme/AppearanceProvider";

import { AskContext, RichAnswer } from "./RichAnswer";
import { plainText, segments } from "./segments";

vi.mock("echarts-for-react", () => ({ default: () => <div data-testid="echarts" /> }));

const ANSWER = `Orders are up this quarter.

\`\`\`openui-lang
root = Stack([kpis, chart, next])
kpis = Grid([a, b, c], 3)
a = Kpi("Orders", 1240, "number", 12.5)
b = Kpi("Revenue", 98000, "currency")
c = Gauge("On time", 92, 100, "percent")
chart = BarChart("Orders by channel", ["web", "phone"], [{name: "Orders", values: [800, 440]}])
next = FollowUps(["Why is web ahead?", "Show last year"])
\`\`\`

Web leads.`;

function draw(text: string, onAsk = vi.fn(), streaming = false) {
  render(
    <MemoryRouter>
      <AppearanceProvider>
        <AskContext.Provider value={onAsk}>
          <RichAnswer text={text} streaming={streaming} />
        </AskContext.Provider>
      </AppearanceProvider>
    </MemoryRouter>,
  );
  return onAsk;
}

describe("segments", () => {
  it("cuts prose from UI blocks, and marks an unclosed block as streaming", () => {
    expect(segments(ANSWER).map((s) => s.kind)).toEqual(["text", "ui", "text"]);
    const open = segments("Here:\n```openui-lang\nroot = Stack([a])\n");
    expect(open[1]).toEqual({ kind: "ui", code: "root = Stack([a])\n", open: true });
    expect(segments("just prose")).toEqual([{ kind: "text", text: "just prose" }]);
    expect(plainText(ANSWER)).toBe("Orders are up this quarter.\n\n[chart]\n\n\nWeb leads.");
  });
});

describe("a rich answer", () => {
  it("draws the block with the insight components and asks a follow-up when clicked", async () => {
    const onAsk = draw(ANSWER);
    expect(screen.getByText("Orders are up this quarter.")).toBeInTheDocument();
    expect(screen.getByText("Web leads.")).toBeInTheDocument();
    const block = await screen.findByTestId("genui-block");
    await waitFor(() => expect(within(block).getAllByTestId("insight-node")).toHaveLength(4));
    expect(within(block).getAllByTestId("insight-kpi-value")[0]).toHaveTextContent("1,240");
    expect(within(block).getByTestId("insight-kpi-delta")).toHaveTextContent("12.5%");
    expect(within(block).getByTestId("insight-gauge")).toBeInTheDocument();
    expect(within(block).getByText("Orders by channel")).toBeInTheDocument();
    await userEvent.click(within(block).getByRole("button", { name: "Why is web ahead?" }));
    expect(onAsk).toHaveBeenCalledWith("Why is web ahead?");
    expect(screen.queryByTestId("genui-errors")).toBeNull();
  });

  it("draws what has arrived of a block still streaming", async () => {
    draw('Here:\n```openui-lang\nroot = Stack([a, b])\na = Kpi("Orders", 5)\n', vi.fn(), true);
    const block = await screen.findByTestId("genui-block");
    expect(block).toHaveAttribute("aria-busy", "true");
    await waitFor(() => expect(within(block).getByTestId("insight-kpi-value")).toHaveTextContent("5"));
  });

  it("says when part of a finished block could not be drawn", async () => {
    draw("```openui-lang\nroot = Stack([x])\nx = Hologram(1)\n```");
    expect(await screen.findByTestId("genui-errors")).toHaveTextContent("could not be drawn");
  });
});
