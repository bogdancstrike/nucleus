import { describe, expect, it, vi } from "vitest";

import { ApiError } from "@/api/client";

import { placeServerFieldError } from "./serverFieldError";

function refusal(field: unknown, message = "link must be a path inside the app or an http(s) address.") {
  return new ApiError(400, { error: "validation_error", message, details: { field } as Record<string, unknown> }, "cid");
}

describe("placeServerFieldError", () => {
  it("puts the message on the field the server names, nested or not", () => {
    const form = { setFields: vi.fn() };
    expect(placeServerFieldError(form, refusal("link"), ["link"])).toBe(true);
    expect(form.setFields).toHaveBeenLastCalledWith([
      { name: "link", errors: ["link must be a path inside the app or an http(s) address."] },
    ]);
    expect(placeServerFieldError(form, refusal("user.avatar_url", "An avatar is an http(s) or inline image address."), ["avatar_url"])).toBe(true);
    expect(form.setFields).toHaveBeenLastCalledWith([
      { name: "avatar_url", errors: ["An avatar is an http(s) or inline image address."] },
    ]);
  });

  it("leaves the form alone for another field, no field, or not an API error", () => {
    const form = { setFields: vi.fn() };
    expect(placeServerFieldError(form, refusal("title"), ["link"])).toBe(false);
    expect(placeServerFieldError(form, refusal(undefined), ["link"])).toBe(false);
    expect(placeServerFieldError(form, new Error("offline"), ["link"])).toBe(false);
    expect(form.setFields).not.toHaveBeenCalled();
  });
});
