import { render, screen } from "@testing-library/react";
import { MemoryRouter } from "react-router-dom";
import { afterEach, beforeEach, describe, expect, it, vi } from "vitest";

import { ErrorBoundary } from "@/app/ErrorBoundary";

import { installStaleBuildRecovery, isStaleChunkError, reloadForNewBuild, resetStaleBuildState } from "./staleBuild";

const reload = vi.fn();
beforeEach(() => {
  window.sessionStorage.clear();
  resetStaleBuildState();
  vi.spyOn(window, "location", "get").mockReturnValue({ ...window.location, reload });
  vi.spyOn(console, "error").mockImplementation(() => {});
});
afterEach(() => {
  vi.restoreAllMocks();
  reload.mockReset();
});

function Throws({ error }: { error: Error }): JSX.Element {
  throw error;
}

describe("a redeploy under an open tab", () => {
  it("recognises chunk-load failures from every browser, and nothing else", () => {
    expect(isStaleChunkError(new TypeError("Failed to fetch dynamically imported module: /assets/DashboardPage-a1.js"))).toBe(true);
    expect(isStaleChunkError(new TypeError("error loading dynamically imported module"))).toBe(true);
    expect(isStaleChunkError(new TypeError("Importing a module script failed."))).toBe(true);
    expect(isStaleChunkError(new Error("Unable to preload CSS for /assets/x.css"))).toBe(true);
    expect(isStaleChunkError("ChunkLoadError: Loading chunk 7 failed")).toBe(true);
    expect(isStaleChunkError(new TypeError("Cannot read properties of undefined"))).toBe(false);
    expect(isStaleChunkError(undefined)).toBe(false);
  });

  it("reloads once, then leaves a repeat failure to the error page", () => {
    expect(reloadForNewBuild()).toBe(true);
    expect(reload).toHaveBeenCalledTimes(1);
    expect(reloadForNewBuild()).toBe(true); // the same page, still reloading: no second reload
    expect(reload).toHaveBeenCalledTimes(1);
    resetStaleBuildState(); // the reloaded page fails again within the minute
    expect(reloadForNewBuild()).toBe(false);
    expect(reload).toHaveBeenCalledTimes(1);
  });

  it("the boundary reloads into the new build instead of calling it a fault", () => {
    render(<MemoryRouter><ErrorBoundary><Throws error={new TypeError("Failed to fetch dynamically imported module: /assets/x.js")} /></ErrorBoundary></MemoryRouter>);
    expect(screen.getByTestId("updating-build")).toHaveTextContent("latest version");
    expect(reload).toHaveBeenCalledTimes(1);
  });

  it("a second stale failure in the same minute is shown as a fault, not a loop", () => {
    reloadForNewBuild();
    resetStaleBuildState();
    render(<MemoryRouter><ErrorBoundary><Throws error={new TypeError("Failed to fetch dynamically imported module")} /></ErrorBoundary></MemoryRouter>);
    expect(screen.queryByTestId("updating-build")).toBeNull();
    expect(reload).toHaveBeenCalledTimes(1);
  });

  it("handles Vite's preload error event", () => {
    const remove = installStaleBuildRecovery();
    const event = new Event("vite:preloadError", { cancelable: true });
    window.dispatchEvent(event);
    expect(event.defaultPrevented).toBe(true);
    expect(reload).toHaveBeenCalledTimes(1);
    resetStaleBuildState();
    const again = new Event("vite:preloadError", { cancelable: true });
    window.dispatchEvent(again);
    expect(again.defaultPrevented).toBe(false);
    remove();
  });
});
