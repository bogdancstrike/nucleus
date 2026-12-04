import type { FormInstance } from "antd";

import { ApiError } from "@/api/client";

/**
 * Put a server's validation message on the field it names.
 *
 * The API answers a refused value with `400 {message, details: {field}}` — an
 * unsafe link, for instance (`javascript:`, `//elsewhere`). A toast alone says
 * what was wrong while the form shows nothing next to the value to fix, so
 * when the named field is one of `names` the message goes on it as well.
 * Returns whether it was placed.
 */
export function placeServerFieldError(
  form: Pick<FormInstance, "setFields">,
  error: unknown,
  names: readonly string[],
): boolean {
  if (!(error instanceof ApiError)) return false;
  const field = error.details["field"];
  if (typeof field !== "string") return false;
  // Nested bodies name the path — `user.avatar_url` for `PUT /me {user: …}`.
  const name = names.find((candidate) => field === candidate || field.endsWith(`.${candidate}`));
  if (!name) return false;
  form.setFields([{ name, errors: [error.message] }]);
  return true;
}
