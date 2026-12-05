/** The colour a status word gets, wherever it is shown: the vocabulary, the lookups, and a category's colour by position. */

import { ACCENT, NEUTRAL, SEMANTIC, SERIES } from "./palette";

/**
 * Status → colour, per domain vocabulary.
 *
 * Keyed by the exact strings the API returns, so a component never has to map
 * a status to a colour itself and two components can never disagree.
 */
export const STATUS_COLORS: Record<string, string> = {
  // lifecycle
  ACTIVE: SEMANTIC.success,
  INACTIVE: NEUTRAL[400],
  SUSPENDED: SEMANTIC.warning,
  LOCKED: SEMANTIC.danger,
  INVITED: SEMANTIC.info,
  ARCHIVED: NEUTRAL[400],
  BLOCKED: SEMANTIC.danger,

  // work
  NEW: SEMANTIC.info,
  ASSIGNED: "#7c3aed",
  IN_PROGRESS: ACCENT[500],
  IN_REVIEW: "#0d9488",
  DONE: SEMANTIC.success,
  COMPLETED: SEMANTIC.success,
  CANCELLED: NEUTRAL[400],
  ON_HOLD: SEMANTIC.warning,
  PLANNING: NEUTRAL[500],

  // support
  OPEN: SEMANTIC.info,
  WAITING_CUSTOMER: SEMANTIC.warning,
  ESCALATED: SEMANTIC.danger,
  RESOLVED: SEMANTIC.success,
  CLOSED: NEUTRAL[400],

  // commerce
  PENDING: SEMANTIC.warning,
  CONFIRMED: SEMANTIC.info,
  PROCESSING: ACCENT[500],
  SHIPPED: "#0d9488",
  DELIVERED: SEMANTIC.success,
  REFUNDED: NEUTRAL[500],
  PAID: SEMANTIC.success,
  UNPAID: SEMANTIC.warning,
  PARTIAL: SEMANTIC.warning,
  OVERDUE: SEMANTIC.danger,

  // operations
  QUEUED: NEUTRAL[500],
  RUNNING: ACCENT[500],
  SUCCEEDED: SEMANTIC.success,
  FAILED: SEMANTIC.danger,
  RETRYING: SEMANTIC.warning,
  HEALTHY: SEMANTIC.success,
  DEGRADED: SEMANTIC.warning,
  UNAVAILABLE: SEMANTIC.danger,
  UNKNOWN: NEUTRAL[400],
  ONLINE: SEMANTIC.success,
  OFFLINE: NEUTRAL[400],
  MAINTENANCE: SEMANTIC.info,
  DECOMMISSIONED: NEUTRAL[400],

  // health / severity
  ON_TRACK: SEMANTIC.success,
  AT_RISK: SEMANTIC.warning,
  OFF_TRACK: SEMANTIC.danger,
  LOW: NEUTRAL[400],
  NORMAL: SEMANTIC.info,
  HIGH: SEMANTIC.warning,
  CRITICAL: SEMANTIC.danger,
  MINOR: NEUTRAL[400],
  MODERATE: SEMANTIC.info,
  MAJOR: SEMANTIC.warning,

  // log levels
  TRACE: NEUTRAL[400],
  DEBUG: NEUTRAL[400],
  INFO: SEMANTIC.info,
  WARNING: SEMANTIC.warning,
  WARN: SEMANTIC.warning,
  ERROR: SEMANTIC.danger,

  // audit results
  SUCCESS: SEMANTIC.success,
  FAILURE: SEMANTIC.danger,
  DENIED: SEMANTIC.warning,
};

export function statusColor(value: string | null | undefined): string {
  if (!value) return NEUTRAL[400];
  return STATUS_COLORS[value.toUpperCase()] ?? NEUTRAL[400];
}

/** The status colour only when there is one — `undefined` otherwise. */
export function knownStatusColor(value: string | null | undefined): string | undefined {
  if (!value) return undefined;
  return STATUS_COLORS[value.toUpperCase()];
}

/**
 * The colour a category should be drawn in.
 *
 * A known status keeps its own colour, so `DONE` is the same green on the
 * chart, in the table and on the board. Anything else takes the next series
 * colour rather than being painted the "unknown" grey — a bar chart of ticket
 * categories is not a chart of statuses, and rendering it entirely grey to
 * signal that would be a strange thing to do to the reader.
 */
export function categoryColor(value: string | null | undefined, index: number): string {
  return knownStatusColor(value) ?? SERIES[index % SERIES.length] ?? SERIES[0];
}
