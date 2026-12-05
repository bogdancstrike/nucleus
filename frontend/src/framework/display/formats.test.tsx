import { screen } from "@testing-library/react";
import userEvent from "@testing-library/user-event";
import { describe, expect, it } from "vitest";

import { renderWithProviders } from "@/test/render";

import { DateValue, formatMoney, Money, NumberValue } from "..";

describe("formatMoney", () => {
  it("puts a known symbol first and an unknown code after", () => {
    expect(formatMoney(1234.4, "EUR")).toBe("€1,234");
    expect(formatMoney(99, "USD")).toBe("$99");
    expect(formatMoney(5, "GBP")).toBe("£5");
    expect(formatMoney(1200, "CHF")).toBe("1,200 CHF");
    expect(formatMoney(null)).toBe("€0");
  });

  it("shortens large amounts only when asked", () => {
    expect(formatMoney(9_999, "EUR", { compact: true })).toBe("€9,999");
    expect(formatMoney(12_400, "EUR", { compact: true })).toBe("€12k");
    expect(formatMoney(1_450_000, "EUR", { compact: true })).toBe("€1.4M");
    expect(formatMoney(23_000_000, "EUR", { compact: true })).toBe("€23M");
    expect(formatMoney(-2_500_000, "EUR", { compact: true })).toBe("€-2.5M");
    expect(formatMoney(12_400, "EUR")).toBe("€12,400");
  });
});

describe("Money, NumberValue and DateValue", () => {
  it("shows the exact amount on hover when shortened", async () => {
    renderWithProviders(<Money value={12_400} compact />);
    await userEvent.hover(screen.getByText("€12k"));
    expect(await screen.findByText("€12,400")).toBeInTheDocument();
  });

  it("writes plain money without a tooltip", () => {
    renderWithProviders(<Money value={12} currency="USD" />);
    expect(screen.getByText("$12")).toHaveClass("nu-num");
  });

  it("formats numbers, percentages and fixed digits, and a dash for nothing", () => {
    renderWithProviders(
      <>
        <span data-testid="n"><NumberValue value={1234567} /></span>
        <span data-testid="p"><NumberValue value={0.426} percent /></span>
        <span data-testid="p1"><NumberValue value={0.426} percent digits={1} /></span>
        <span data-testid="d"><NumberValue value={3} digits={2} /></span>
        <span data-testid="none"><NumberValue value={null} /></span>
        <span data-testid="nan"><NumberValue value={Number.NaN} empty="n/a" /></span>
      </>,
    );
    expect(screen.getByTestId("n")).toHaveTextContent("1,234,567");
    expect(screen.getByTestId("p")).toHaveTextContent("43%");
    expect(screen.getByTestId("p1")).toHaveTextContent("42.6%");
    expect(screen.getByTestId("d")).toHaveTextContent("3.00");
    expect(screen.getByTestId("none")).toHaveTextContent("—");
    expect(screen.getByTestId("nan")).toHaveTextContent("n/a");
  });

  it("writes a date, a date and time, a relative time with the exact one on hover, and a dash for nothing", async () => {
    const at = "2026-03-04T10:20:30Z";
    renderWithProviders(
      <>
        <span data-testid="date"><DateValue value={at} /></span>
        <span data-testid="dt"><DateValue value={new Date(at)} mode="datetime" /></span>
        <span data-testid="rel"><DateValue value={new Date(Date.now() - 3 * 3600_000).toISOString()} mode="relative" /></span>
        <span data-testid="none"><DateValue value={null} /></span>
        <span data-testid="bad"><DateValue value="not a date" empty="unknown" /></span>
      </>,
    );
    expect(screen.getByTestId("date").querySelector("time")).toHaveAttribute("dateTime", "2026-03-04T10:20:30.000Z");
    expect(screen.getByTestId("date").textContent).toMatch(/2026/);
    expect(screen.getByTestId("dt").textContent!.length).toBeGreaterThan(screen.getByTestId("date").textContent!.length);
    expect(screen.getByTestId("rel")).toHaveTextContent(/3 hours? ago|3h/);
    expect(screen.getByTestId("none")).toHaveTextContent("—");
    expect(screen.getByTestId("bad")).toHaveTextContent("unknown");
    await userEvent.hover(screen.getByTestId("rel").querySelector("time")!);
    expect(await screen.findByRole("tooltip")).toBeInTheDocument();
  });
});
