import { renderHook } from "@testing-library/react";
import { afterEach, describe, expect, it, vi } from "vitest";

import { pinAwayFromHole, useFollowTarget } from "./useFollowTarget";

function mask(y: number, height: number) {
  document.body.innerHTML = `<div class="nx-ov-tour ant-tour-mask"><svg><mask><rect></rect><rect y="${y}" height="${height}"></rect></mask></svg></div>`;
}

afterEach(() => {
  document.body.innerHTML = "";
  delete document.documentElement.dataset["nuTourPin"];
  vi.useRealTimers();
});

describe("pinAwayFromHole", () => {
  it("pins the panel to the half of the screen the spotlight is not in", () => {
    // jsdom: the svg has no box, so the window's height (768) is the frame.
    mask(500, 200);
    pinAwayFromHole();
    expect(document.documentElement.dataset["nuTourPin"]).toBe("top");
    mask(40, 100);
    pinAwayFromHole();
    expect(document.documentElement.dataset["nuTourPin"]).toBe("bottom");
  });

  it("forgets the choice when there is no spotlight", () => {
    document.documentElement.dataset["nuTourPin"] = "top";
    pinAwayFromHole();
    expect(document.documentElement.dataset["nuTourPin"]).toBeUndefined();
  });
});

describe("useFollowTarget", () => {
  it("passes scrolls and the moments after a step on to the Tour as a resize, and stops when closed", () => {
    vi.useFakeTimers();
    vi.spyOn(window, "requestAnimationFrame").mockImplementation((callback) => setTimeout(() => callback(0), 0) as unknown as number);
    const resized = vi.fn();
    window.addEventListener("resize", resized);
    mask(500, 200);
    const { rerender, unmount } = renderHook(({ open, step }) => useFollowTarget(open, step), { initialProps: { open: true, step: 0 } });

    document.dispatchEvent(new Event("scroll"));
    document.dispatchEvent(new Event("scroll"));
    vi.advanceTimersByTime(5);
    // Two scrolls in one frame are one resize.
    expect(resized).toHaveBeenCalledTimes(1);
    expect(document.documentElement.dataset["nuTourPin"]).toBe("top");

    vi.advanceTimersByTime(1000);
    expect(resized.mock.calls.length).toBeGreaterThanOrEqual(4);

    rerender({ open: false, step: 0 });
    expect(document.documentElement.dataset["nuTourPin"]).toBeUndefined();
    const before = resized.mock.calls.length;
    document.dispatchEvent(new Event("scroll"));
    vi.advanceTimersByTime(1000);
    expect(resized).toHaveBeenCalledTimes(before);
    unmount();
    window.removeEventListener("resize", resized);
  });
});
