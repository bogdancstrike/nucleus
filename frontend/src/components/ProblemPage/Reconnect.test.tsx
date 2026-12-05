import { act, render, screen } from "@testing-library/react";
import userEvent from "@testing-library/user-event";
import { delay, http, HttpResponse } from "msw";
import { MemoryRouter } from "react-router-dom";
import { afterEach, beforeEach, describe, expect, it, vi } from "vitest";

import { ApiError } from "@/api/client";
import { server } from "@/test/server";

import { ProblemPage } from ".";
import { failureDetail } from "./failureDetail";

const NGINX = `<html> <head><title>502 Bad Gateway</title></head> <body> <center><h1>502 Bad Gateway</h1></center>
<hr><center>nginx/1.31.8</center> </body> </html> <!-- a padding to disable MSIE and Chrome friendly error page -->`;

describe("failureDetail", () => {
  it("keeps a proxy page's title and never its markup", () => {
    const error = new ApiError(502, { message: NGINX } as never, "c1");
    expect(failureDetail(error)).toBe("502 Bad Gateway");
  });
  it("says a refused connection in words", () => {
    expect(failureDetail(new TypeError("Failed to fetch"))).toBe("No response — the connection was refused");
  });
  it("prefixes the status, cuts long text and is null for nothing", () => {
    expect(failureDetail(new ApiError(503, { message: "busy" } as never, "c"))).toBe("503 · busy");
    expect(failureDetail(new ApiError(500, { message: "<html><body>x</body></html>" } as never, "c"))).toBe("HTTP 500");
    expect(failureDetail("x".repeat(400))).toHaveLength(160);
    expect(failureDetail(undefined)).toBeNull();
  });
});

describe("the reconnect panel", () => {
  beforeEach(() => vi.useFakeTimers({ shouldAdvanceTime: true }));
  afterEach(() => vi.useRealTimers());

  it("counts down a minute between visible checks, pings quietly underneath, and runs onBack once", async () => {
    let up = false;
    let pings = 0;
    server.use(
      http.get("/platform/meta/app", () => {
        pings += 1;
        return up ? HttpResponse.json({}) : new HttpResponse(NGINX, { status: 502 });
      }),
    );
    const onBack = vi.fn();
    render(<ProblemPage standalone kind="maintenance" onRetry={onBack} detail="502 Bad Gateway" />);
    const panel = screen.getByTestId("problem-reconnect");
    expect(panel).toHaveTextContent("Reconnecting automatically");
    expect(panel).toHaveTextContent("Next check in 1:00");
    expect(panel).toHaveTextContent("01min");

    // Quiet pings every five seconds: no attempt counted, the minute keeps running.
    await act(() => vi.advanceTimersByTimeAsync(11_000));
    expect(pings).toBe(2);
    expect(panel).toHaveTextContent("0attempts");
    expect(panel).toHaveTextContent(/Next check in 0:4[89]/);

    // The minute runs out: a visible check, counted, and the countdown restarts.
    await act(() => vi.advanceTimersByTimeAsync(50_000));
    expect(panel).toHaveTextContent("1 attempt");
    expect(panel).toHaveTextContent(/Next check in (1:00|0:59)/);
    expect(onBack).not.toHaveBeenCalled();

    // Back: the next quiet ping reloads, without waiting out the minute.
    up = true;
    await act(() => vi.advanceTimersByTimeAsync(5_600));
    expect(onBack).toHaveBeenCalledTimes(1);
    expect(panel).toHaveTextContent("Back online");
    await act(() => vi.advanceTimersByTimeAsync(70_000));
    expect(onBack).toHaveBeenCalledTimes(1);
  });

  it("checks at once when asked, when the browser is back online, or when the tab is looked at", async () => {
    let pings = 0;
    server.use(http.get("/platform/meta/app", () => (pings += 1, new HttpResponse(null, { status: 503 }))));
    render(<ProblemPage standalone kind="maintenance" onRetry={() => {}} />);
    const user = userEvent.setup({ advanceTimers: vi.advanceTimersByTime });
    await user.click(screen.getByTestId("problem-check-now"));
    await act(() => vi.advanceTimersByTimeAsync(50));
    expect(pings).toBe(1);
    await act(async () => {
      window.dispatchEvent(new Event("online"));
      await vi.advanceTimersByTimeAsync(50);
    });
    expect(pings).toBe(2);
    await act(async () => {
      document.dispatchEvent(new Event("visibilitychange"));
      await vi.advanceTimersByTimeAsync(50);
    });
    expect(pings).toBe(3);
  });

  it("gives up on a ping that never answers, so a hung proxy does not stop the checks", async () => {
    let pings = 0;
    server.use(http.get("/platform/meta/app", async () => {
      pings += 1;
      if (pings === 1) await delay("infinite");
      return new HttpResponse(null, { status: 503 });
    }));
    render(<ProblemPage standalone kind="maintenance" onRetry={() => {}} />);
    await act(() => vi.advanceTimersByTimeAsync(5_300)); // the first quiet ping hangs
    expect(pings).toBe(1);
    await act(() => vi.advanceTimersByTimeAsync(15_000)); // timed out at 13 s, the next ping at 18 s
    expect(pings).toBe(2);
  });

  it("is not on the in-app gallery page, where the API is plainly up", () => {
    render(<MemoryRouter><ProblemPage kind="maintenance" onRetry={() => {}} /></MemoryRouter>);
    expect(screen.queryByTestId("problem-reconnect")).toBeNull();
  });
});

describe("technical details", () => {
  it("sit behind a disclosure, as plain text", () => {
    render(<ProblemPage standalone kind="maintenance" detail="502 Bad Gateway" />);
    const details = screen.getByTestId("problem-detail");
    expect(details.tagName).toBe("DETAILS");
    expect(details).toHaveTextContent("Technical details");
    expect(details).toHaveTextContent("502 Bad Gateway");
  });
});
