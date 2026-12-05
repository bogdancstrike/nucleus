import { act, fireEvent, render, screen, waitFor } from "@testing-library/react";
import userEvent from "@testing-library/user-event";
import { afterEach, describe, expect, it, vi } from "vitest";

import GenUiBlock from "./GenUiBlock";
import { loadBlockState, repairRequest, saveBlockState } from "./blockState";

afterEach(() => window.localStorage.clear());

const CODE = `root = Stack([f, m])
$n = 2
f = NumberField("Count", $n)
m = Metric("Twice", $n * 2)`;

describe("a block remembers what the reader set", () => {
  it("saves state per message and block, and restores it when drawn again", async () => {
    const { unmount } = render(<GenUiBlock code={CODE} streaming={false} stateKey="msg-1:0" />);
    const field = await screen.findByRole("spinbutton", { name: "Count" });
    fireEvent.change(field, { target: { value: "7" } });
    await waitFor(() => expect(screen.getByTestId("genui-metric")).toHaveTextContent("14"));
    await waitFor(() => expect(loadBlockState("msg-1:0")).toBeTruthy(), { timeout: 2000 });
    unmount();
    render(<GenUiBlock code={CODE} streaming={false} stateKey="msg-1:0" />);
    await waitFor(() => expect(screen.getByTestId("genui-metric")).toHaveTextContent("14"));
  });

  it("ignores missing keys, junk and oversized state, and prunes old entries", () => {
    expect(loadBlockState(undefined)).toBeUndefined();
    window.localStorage.setItem("nu_genui_state:bad", "{not json");
    expect(loadBlockState("bad")).toBeUndefined();
    window.localStorage.setItem("nu_genui_state:arr", "[1]");
    expect(loadBlockState("arr")).toBeUndefined();
    saveBlockState(undefined, { a: 1 });
    saveBlockState("big", { a: "x".repeat(30_000) });
    expect(loadBlockState("big")).toBeUndefined();
    for (let i = 0; i < 205; i++) saveBlockState(`k${i}`, { i });
    expect(Object.keys(window.localStorage).filter((k) => k.startsWith("nu_genui_state:")).length).toBeLessThanOrEqual(200);
  });
});

describe("a block that could not be drawn", () => {
  it("offers to ask the assistant to fix it, naming what failed", async () => {
    const onAsk = vi.fn();
    render(<GenUiBlock code={"root = Stack([x])\nx = Hologram(1)"} streaming={false} onAsk={onAsk} />);
    await act(async () => {
      await userEvent.click(await screen.findByTestId("genui-repair"));
    });
    expect(String(onAsk.mock.calls[0]?.[0])).toMatch(/could not be drawn:\n- .*\nPlease send a corrected openui-lang block\./);
  });

  it("describes errors by statement and component, leaving out warnings", () => {
    expect(repairRequest([{ message: "Unknown component", statementId: "x", component: "Hologram" }, { message: "meh", severity: "warning" }, { message: "Bad" }]))
      .toBe("The interactive part of your last answer could not be drawn:\n- x / Hologram: Unknown component\n- block: Bad\nPlease send a corrected openui-lang block.");
  });
});
