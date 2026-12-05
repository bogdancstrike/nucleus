/** Reading a row for a bulk action: whether a click opens it, what to call it, and why a change is refused. */

import type { ExplorerResource } from "@/api/explorer";

/**
 * Whether a click on a table row means "open this record".
 *
 * It does not when the click landed on a control: a checkbox, a button, a link
 * or a menu trigger. Adding row selection to a table whose rows navigate on
 * click made ticking a box *open the record* — the click bubbled to the row
 * and the reader lost the page they were selecting on. Found by the first test
 * that tried to tick one.
 *
 * Read off the DOM rather than by stopping propagation in every cell: a table
 * has one row handler and a dozen kinds of control in it, and the rule "a
 * control's click belongs to the control" is one sentence in one place.
 *
 * Takes the *target* rather than the event: AntD types `onRow`'s handler with
 * `MouseEvent<any>`, and a parameter narrower than that is an unsafe argument.
 * The target is all this needs, and it is typed.
 */
export function opensRecord(target: EventTarget | null): boolean {
  return !(target instanceof Element
    ? target.closest(
        ".ant-table-selection-column, .ant-checkbox-wrapper, button, a, [role='button']",
      )
    : null);
}

/**
 * What to call one row out loud.
 *
 * The *reference* first, where a dataset has one: "Select TIC-00042" is what
 * somebody would say, and it is short enough to hear twenty-five times. The
 * declared title is the fallback, and the order after that mirrors the
 * server's own `label_for` so the spoken name and the audited name agree.
 */
export function nameOf(row: Record<string, unknown>, resource: ExplorerResource | undefined): string {
  for (const name of [
    resource?.subtitle_field,
    "reference",
    "code",
    resource?.title_field,
    "name",
  ]) {
    const value = name ? row[name] : undefined;
    if (typeof value === "string" && value) return value;
  }
  return "this row";
}

export const BULK_REFUSAL = "Your role does not include records.bulk";

/** Why the change button is off — the permission, or the dataset (§76). */
export function updateRefusal(resource: ExplorerResource | undefined): string {
  if (!resource?.can_edit) return "Your role does not include records.update";
  return `${resource.label} has no field a bulk change can set`;
}
