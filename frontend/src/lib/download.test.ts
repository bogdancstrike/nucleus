import { describe, expect, it, vi } from "vitest";

import { startDownload } from "./download";

describe("startDownload", () => {
  it("clicks a detached, opener-less anchor and leaves nothing behind", () => {
    const clicked: HTMLAnchorElement[] = [];
    const spy = vi.spyOn(HTMLAnchorElement.prototype, "click").mockImplementation(function (this: HTMLAnchorElement) {
      clicked.push(this);
    });
    startDownload("https://storage.example/file?sig=1");
    expect(clicked).toHaveLength(1);
    expect(clicked[0]!.href).toBe("https://storage.example/file?sig=1");
    expect(clicked[0]!.rel).toBe("noopener noreferrer");
    expect(document.querySelector("a[href*='storage.example']")).toBeNull();
    spy.mockRestore();
  });
});
