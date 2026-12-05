import { render } from "@testing-library/react";
import { useRef } from "react";
import { describe, expect, it, vi } from "vitest";

import { useFillHeight } from "./useFillHeight";

function Panel({ gap, min }: { gap?: number; min?: number }) {
  const ref = useRef<HTMLDivElement>(null);
  useFillHeight(ref, { gap, min });
  return <div><div ref={ref} data-testid="panel" /></div>;
}

describe("useFillHeight", () => {
  it("reaches the bottom of the window from wherever the panel starts, and follows a resize", () => {
    vi.spyOn(HTMLElement.prototype, "getBoundingClientRect").mockReturnValue({ top: 200 } as DOMRect);
    window.innerHeight = 1000;
    const { getByTestId, unmount } = render(<Panel gap={20} />);
    expect(getByTestId("panel").style.height).toBe("780px");
    window.innerHeight = 800;
    window.dispatchEvent(new Event("resize"));
    expect(getByTestId("panel").style.height).toBe("580px");
    unmount();
    vi.restoreAllMocks();
  });

  it("never goes below its minimum", () => {
    vi.spyOn(HTMLElement.prototype, "getBoundingClientRect").mockReturnValue({ top: 700 } as DOMRect);
    window.innerHeight = 800;
    const { getByTestId } = render(<Panel min={420} />);
    expect(getByTestId("panel").style.height).toBe("420px");
    vi.restoreAllMocks();
  });
});
