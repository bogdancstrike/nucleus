import { describe, expect, it } from "vitest";

import { isAppPath } from "./appPath";

describe("isAppPath", () => {
  it("accepts a path of our own", () => {
    expect(isAppPath("/tickets/42")).toBe(true);
    expect(isAppPath("/")).toBe(true);
  });

  it("refuses anything that leaves the origin", () => {
    expect(isAppPath("//evil.example/x")).toBe(false);
    expect(isAppPath("/\\evil.example")).toBe(false);
    expect(isAppPath("https://evil.example")).toBe(false);
    expect(isAppPath("javascript:alert(1)")).toBe(false);
    expect(isAppPath("")).toBe(false);
  });
});
