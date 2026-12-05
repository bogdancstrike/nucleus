import { act, fireEvent, render, screen, waitFor, within } from "@testing-library/react";
import userEvent from "@testing-library/user-event";
import { BuiltinActionType, type ActionEvent } from "@openuidev/react-lang";
import { MemoryRouter } from "react-router-dom";
import { describe, expect, it, vi } from "vitest";

import { AppearanceProvider } from "@/theme/AppearanceProvider";

import { describeForm } from "./forms";
import { bytes, genuiFunctions } from "./functions";
import GenUiBlock, { routeAction } from "./GenUiBlock";

vi.mock("echarts-for-react", () => ({ default: () => <div data-testid="echarts" /> }));

function draw(code: string, onAsk = vi.fn()) {
  render(
    <MemoryRouter>
      <AppearanceProvider>
        <GenUiBlock code={code} streaming={false} onAsk={onAsk} />
      </AppearanceProvider>
    </MemoryRouter>,
  );
  return onAsk;
}

const VRAM = `root = Stack([inputs, out, buttons, notes])
$users = 8
$ctx = 8
inputs = Card("Load", [NumberField("Concurrent users", $users, 1, 256), Choice("Context", ["4", "8", "32"], $ctx)])
kv = $users * $ctx * 0.25
total = 54 + kv
out = Grid([Metric("KV cache", kv, "GB", 1), Metric("Total VRAM", total, "GB", 1, total > 141 ? "danger" : "success"), Meter("H200 memory", total, 141, "GB")], 3)
buttons = Buttons([Button("Max load", @Set($users, 64)), Button("Reset", @Reset($users, $ctx)), Button("Explain", @ToAssistant("Explain the VRAM at " + $users + " users"))])
notes = Accordion([{title: "Assumptions", content: Text("Weights 54 GB; 0.25 GB of KV cache per user per 1k tokens.", "muted")}])`;

describe("an interactive answer", () => {
  it("recomputes live as inputs change, and buttons set, reset and ask", async () => {
    const onAsk = draw(VRAM);
    const metrics = await screen.findAllByTestId("genui-metric");
    expect(metrics[1]).toHaveTextContent("70");
    expect(metrics[1]).toHaveClass("is-success");

    const users = screen.getByRole("spinbutton", { name: "Concurrent users" });
    await userEvent.clear(users);
    await userEvent.type(users, "40");
    await waitFor(() => expect(screen.getAllByTestId("genui-metric")[1]).toHaveTextContent("134"));
    await userEvent.click(screen.getByText("32"));
    await waitFor(() => expect(screen.getAllByTestId("genui-metric")[1]).toHaveClass("is-danger"));
    expect(screen.getByTestId("genui-meter")).toHaveClass("is-danger");

    await userEvent.click(screen.getByRole("button", { name: "Max load" }));
    await waitFor(() => expect(screen.getByRole("spinbutton", { name: "Concurrent users" })).toHaveValue("64"));
    await userEvent.click(screen.getByRole("button", { name: "Reset" }));
    await waitFor(() => expect(screen.getAllByTestId("genui-metric")[1]).toHaveTextContent("70"));
    await userEvent.click(screen.getByRole("button", { name: "Explain" }));
    expect(onAsk).toHaveBeenCalledWith("Explain the VRAM at 8 users");

    await userEvent.click(screen.getByText("Assumptions"));
    expect(await screen.findByText(/Weights 54 GB/)).toBeInTheDocument();
  });

  it("a slider moves its value and everything reading it", async () => {
    draw(`root = Stack([s, m])
$n = 10
s = Slider("Users", $n, 0, 100, 5, "users")
m = Metric("Doubled", $n * 2)`);
    const slider = await screen.findByRole("slider", { name: "Users" });
    expect(screen.getByText("10 users")).toBeInTheDocument();
    slider.focus();
    fireEvent.keyDown(slider, { key: "ArrowRight", keyCode: 39 });
    await waitFor(() => expect(screen.getByTestId("genui-metric")).toHaveTextContent("30"));
  });

  it("a form validates every field and only then sends what was filled in", async () => {
    const onAsk = draw(`root = Stack([f])
f = Form("booking", [TextField("Name", null, "Ada", {required: true, minLength: 2}), TextField("Email", null, null, {required: true, email: true}), MultiChoice("Rooms", ["Single", "Double"]), DateField("Arrival"), TextArea("Notes"), Checkbox("I accept the terms", null, {required: true})], "Book", null, "Book a room")`);
    const form = await screen.findByTestId("genui-form");
    expect(within(form).getByText("Book a room")).toBeInTheDocument();
    await userEvent.click(within(form).getByRole("button", { name: "Book" }));
    expect(within(form).getAllByRole("alert").length).toBeGreaterThanOrEqual(3);
    expect(onAsk).not.toHaveBeenCalled();

    await userEvent.type(within(form).getByRole("textbox", { name: "Name" }), "Ada");
    await userEvent.type(within(form).getByRole("textbox", { name: "Email" }), "not-an-email");
    await userEvent.click(within(form).getByRole("checkbox"));
    await userEvent.click(within(form).getByRole("button", { name: "Book" }));
    expect(onAsk).not.toHaveBeenCalled();
    await userEvent.clear(within(form).getByRole("textbox", { name: "Email" }));
    await userEvent.type(within(form).getByRole("textbox", { name: "Email" }), "ada@example.com");
    await userEvent.type(within(form).getByRole("textbox", { name: "Notes" }), "Late check-in");
    await userEvent.click(within(form).getByRole("button", { name: "Book" }));
    await waitFor(() => expect(onAsk).toHaveBeenCalledTimes(1));
    const message = String(onAsk.mock.calls[0]?.[0]);
    expect(message).toMatch(/^Book\n/);
    expect(message).toContain("- name: Ada");
    expect(message).toContain("- email: ada@example.com");
    expect(message).toContain("- notes: Late check-in");
    expect(message).toContain("- i accept the terms: yes");
    expect(within(form).getByRole("button", { name: "Sent" })).toBeDisabled();
  });

  it("lays out a dashboard with filters, KPIs, panels and tabs", async () => {
    draw(`root = Stack([d])
$region = "EU"
d = Dashboard("Sales", [Kpi("Orders", 12), Metric("Region", $region)], [Tabs([{label: "Chart", content: BarChart("By month", ["Jan", "Feb"], [{name: "Orders", values: [4, 8]}])}, {label: "Note", content: Text("Hello")}]), Switch("Include returns", true)], [Choice("Region", ["EU", "US"], $region)], "Last 30 days")`);
    const dashboard = await screen.findByTestId("genui-dashboard");
    expect(within(dashboard).getByText("Last 30 days")).toBeInTheDocument();
    expect(within(dashboard).getByTestId("genui-metric")).toHaveTextContent("EU");
    await userEvent.click(within(dashboard).getByText("US"));
    await waitFor(() => expect(within(dashboard).getByTestId("genui-metric")).toHaveTextContent("US"));
    await userEvent.click(within(dashboard).getByRole("tab", { name: "Note" }));
    expect(await within(dashboard).findByText("Hello")).toBeInTheDocument();
    expect(within(dashboard).getByRole("switch", { name: "Include returns" })).toBeChecked();
  });
});

describe("what leaves a block", () => {
  const event = (over: Partial<ActionEvent>): ActionEvent => ({ type: BuiltinActionType.ContinueConversation, params: {}, humanFriendlyMessage: "", ...over });

  it("opens only app paths and https pages, and asks questions and forms in the chat", () => {
    const open = vi.fn<(url: string) => void>();
    const ask = vi.fn<(question: string) => void>();
    for (const url of ["/tickets/1", "https://example.com", "//evil.example", "javascript:alert(1)", "http://plain.example", 3]) {
      routeAction(event({ type: BuiltinActionType.OpenUrl, params: { url } }), ask, open);
    }
    expect(open.mock.calls.map((c) => c[0])).toEqual(["/tickets/1", "https://example.com"]);
    routeAction(event({ humanFriendlyMessage: "  Why?  " }), ask, open);
    routeAction(event({ params: { context: "From context" } }), ask, open);
    routeAction(event({}), ask, open);
    routeAction(event({ humanFriendlyMessage: "Send", formName: "f", formState: { f: { a: { value: 1 } } } }), ask, open);
    expect(ask.mock.calls.map((c) => c[0])).toEqual(["Why?", "From context", "Send\n- a: 1"]);
  });

  it("describes a submitted form, skipping empty fields", () => {
    expect(describeForm("Go", { f: { name: "Ada", tags: ["a", "b"], empty: "", none: null, list: [], ok: false } })).toBe(
      "Go\n- name: Ada\n- tags: a, b\n- ok: no");
    expect(describeForm("Go", undefined)).toBe("Go");
    expect(describeForm("Go", { f: "x", g: [1] })).toBe("Go");
  });

  it("computes with the helper functions", () => {
    const fn = Object.fromEntries(genuiFunctions.map((f) => [f.name, f.fn as (a: Record<string, number | string>) => unknown]));
    expect(fn["Pow"]!({ base: 2, exponent: 10 })).toBe(1024);
    expect(fn["Clamp"]!({ value: 12, min: 0, max: 10 })).toBe(10);
    expect(fn["Percent"]!({ part: 1, total: 4 })).toBe(25);
    expect(fn["Percent"]!({ part: 1, total: 0 })).toBe(0);
    expect(fn["Format"]!({ value: 2048, format: "bytes" })).toBe("2.00 TB");
    expect(String(fn["Format"]!({ value: 1234, format: "number" }))).toMatch(/1[,.]?2/);
    expect([bytes(0.5), bytes(80), bytes(Number.NaN)]).toEqual(["512 MB", "80.0 GB", "—"]);
  });
});

it("keeps state across a re-render of the same answer", async () => {
  draw(`root = Stack([s])\n$v = 1\ns = NumberField("Count", $v)`);
  const field = await screen.findByRole("spinbutton", { name: "Count" });
  await act(async () => {
    await userEvent.clear(field);
    await userEvent.type(field, "5");
  });
  expect(screen.getByRole("spinbutton", { name: "Count" })).toHaveValue("5");
});
