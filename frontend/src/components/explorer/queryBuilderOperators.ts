/** How the platform's filter operators map onto the query builder's, per field kind. */

import type { ExplorerField, FieldKind } from "@/api/explorer";

/** The builder type each backend field kind is edited as. */
export const BUILDER_TYPE: Record<FieldKind, string> = {
  text: "text",
  // Compared as text server-side; the widget is a plain input either way.
  uuid: "text",
  json: "text",
  array: "text",
  enum: "select",
  bool: "boolean",
  number: "number",
  datetime: "datetime",
};

/**
 * "Has no value" is spelled `is_empty` for text and `is_null` everywhere else.
 * Both reach `empty`/`not_empty` in `core/query.py`, which treats NULL and the
 * empty string as the same absence, so `exists` collapses onto `not_empty`.
 */
export const PRESENCE_AS_EMPTY = {
  empty: "is_empty",
  not_empty: "is_not_empty",
  exists: "is_not_empty",
  not_exists: "is_empty",
} as const;

export const PRESENCE_AS_NULL = {
  empty: "is_null",
  not_empty: "is_not_null",
  exists: "is_not_null",
  not_exists: "is_null",
} as const;

export const EQUALITY = { eq: "equal", ne: "not_equal" } as const;

/** `before`/`after` are the date spelling of `lt`/`gt`; one widget serves both. */
export const ORDERING = {
  gt: "greater",
  after: "greater",
  gte: "greater_or_equal",
  lt: "less",
  before: "less",
  lte: "less_or_equal",
  between: "between",
} as const;

export const MEMBERSHIP = { in: "select_any_in", not_in: "select_not_any_in" } as const;

/** Backend operator → builder operator, per builder type. */
export const OPERATOR_BY_TYPE: Record<string, Record<string, string>> = {
  text: {
    ...EQUALITY,
    contains: "like",
    not: "not_like",
    starts: "starts_with",
    ends: "ends_with",
    ...MEMBERSHIP,
    ...PRESENCE_AS_EMPTY,
  },
  select: {
    eq: "select_equals",
    ne: "select_not_equals",
    ...MEMBERSHIP,
    ...PRESENCE_AS_NULL,
  },
  boolean: { ...EQUALITY, ...PRESENCE_AS_NULL },
  number: { ...EQUALITY, ...ORDERING, ...MEMBERSHIP, ...PRESENCE_AS_NULL },
  datetime: { ...EQUALITY, ...ORDERING, ...PRESENCE_AS_NULL },
};

/**
 * The builder operator for one backend operator on one field kind, or
 * `undefined` when the pairing has no equivalent — which the catalogue should
 * never produce, and the contract test asserts it does not.
 */
export function builderOperator(kind: FieldKind, operator: string): string | undefined {
  return OPERATOR_BY_TYPE[BUILDER_TYPE[kind]]?.[operator];
}

/** The builder operators offered for a field, in the catalogue's order. */
export function builderOperators(field: ExplorerField): string[] {
  const mapped = field.operators
    .map((operator) => builderOperator(field.kind, operator))
    .filter((operator): operator is string => Boolean(operator));
  // `before`/`after` collapse onto `less`/`greater`, and `exists` onto
  // `is_not_empty`; the dropdown must list each choice once.
  return [...new Set(mapped)];
}
