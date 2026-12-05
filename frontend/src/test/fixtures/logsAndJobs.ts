/** System log lines and background jobs. */



/**
 * The system log (§22).
 *
 * Enough shape to exercise the page's three real behaviours: the severity
 * floor, the cursor tail, and a line whose detail carries siblings. The tail
 * is modelled honestly — `after` returns only what follows that id — because a
 * fixture that always returned the same rows would let the page repeat lines
 * forever and the test would still pass.
 */
export const logRows: Record<string, unknown>[] = [];

export const LOG_LEVELS = ["DEBUG", "INFO", "WARNING", "ERROR", "CRITICAL"] as const;

export function logLine(overrides: Record<string, unknown>): Record<string, unknown> {
  return {
    service: "platform-api",
    logger: "api.request",
    correlation_id: "aaaabbbbccccdddd",
    trace_id: null,
    user_id: null,
    host: "api-7f9c",
    environment: "production",
    duration_ms: 24,
    status_code: 200,
    has_context: true,
    has_stack_trace: false,
    ...overrides,
  };
}

export function seedLogs(): void {
  logRows.length = 0;
  logRows.push(
    logLine({
      id: "log-1", logged_at: "2026-09-08T10:00:00Z", level: "INFO",
      message: "GET /platform/api/me → 200", duration_ms: 19,
    }),
    logLine({
      id: "log-2", logged_at: "2026-09-08T10:00:05Z", level: "WARNING",
      message: "GET /platform/api/records/nonesuch → 404", status_code: 404, duration_ms: 3,
    }),
    // The slow one, and the one with a trace — the two rows the detail pane
    // and the "Took" column exist for.
    logLine({
      id: "log-3", logged_at: "2026-09-08T10:00:09Z", level: "ERROR",
      message: "POST /platform/api/records/order → 500", status_code: 500,
      duration_ms: 2410, has_stack_trace: true, correlation_id: "shared-request",
    }),
    logLine({
      id: "log-4", logged_at: "2026-09-08T10:00:08Z", level: "INFO",
      message: "POST /platform/api/records/order → in", correlation_id: "shared-request",
      duration_ms: 61,
    }),
    logLine({
      id: "log-5", logged_at: "2026-09-08T10:00:11Z", level: "DEBUG",
      message: "cache miss for dashboard:kpi", logger: "src.core.cache", duration_ms: 1,
    }),
  );
}

seedLogs();

export function resetLogs(): void {
  seedLogs();
}

/** `min_level` is a severity floor, exactly as the server treats it. */
export function atLeast(level: string): string[] {
  const index = LOG_LEVELS.indexOf(level as (typeof LOG_LEVELS)[number]);
  return index < 0 ? [...LOG_LEVELS] : LOG_LEVELS.slice(index);
}

export function matchingLogs(url: URL): Record<string, unknown>[] {
  const term = (url.searchParams.get("q") ?? "").toLowerCase();
  const minLevel = url.searchParams.get("min_level") ?? "";
  const service = url.searchParams.get("service") ?? "";
  const allowed = minLevel ? atLeast(minLevel) : null;
  return logRows.filter((row) => {
    if (allowed && !allowed.includes(String(row["level"]))) return false;
    if (service && String(row["service"]) !== service) return false;
    if (term) {
      const haystack = [row["message"], row["logger"], row["correlation_id"]]
        .map((value) => (typeof value === "string" ? value.toLowerCase() : ""))
        .join(" ");
      if (!haystack.includes(term)) return false;
    }
    return true;
  });
}

export function byNewest(rows: Record<string, unknown>[]): Record<string, unknown>[] {
  return [...rows].sort((left, right) =>
    String(right["logged_at"]).localeCompare(String(left["logged_at"])),
  );
}

/**
 * The background job queue (§23).
 *
 * One job per state that matters to the page: a failure inside its attempts (a
 * real Retry), one that has used them all (a *refused* Retry, which is the §76
 * case), one running (cancellable, not retryable), one succeeded, and one
 * retrying with the error that caused it. `can_retry`/`can_cancel` are
 * computed here from the same rules the server uses, because a fixture that
 * hardcoded them could disagree with the service and the test would still
 * pass.
 */
export const jobRows: Record<string, unknown>[] = [];

export const JOB_STATUSES = [
  "QUEUED", "RUNNING", "RETRYING", "SUCCEEDED", "FAILED", "CANCELLED",
] as const;

export const JOB_TERMINAL = ["SUCCEEDED", "FAILED", "CANCELLED"];

export const JOB_CANCELLABLE = ["QUEUED", "RUNNING", "RETRYING"];

export function job(overrides: Record<string, unknown>): Record<string, unknown> {
  const row: Record<string, unknown> = {
    kind: "EXPORT",
    queue: "default",
    priority: "NORMAL",
    progress: 0,
    total_units: 100,
    processed_units: 0,
    failed_units: 0,
    attempt: 1,
    max_attempts: 3,
    started_at: "2026-09-08T09:00:00Z",
    finished_at: null,
    scheduled_for: null,
    duration_ms: null,
    initiated_by_label: "Ada Administrator",
    error_message: null,
    created_at: "2026-09-08T08:59:00Z",
    ...overrides,
  };
  // Derived, never stored: the same two rules the service applies.
  return {
    ...row,
    can_retry:
      JOB_TERMINAL.includes(String(row["status"])) &&
      Number(row["attempt"]) < Number(row["max_attempts"]),
    can_cancel: JOB_CANCELLABLE.includes(String(row["status"])),
    can_allow_attempts:
      Number(row["attempt"]) >= Number(row["max_attempts"]) &&
      Number(row["max_attempts"]) < 10,
  };
}

export function seedJobs(): void {
  jobRows.length = 0;
  jobRows.push(
    job({
      id: "job-failed", reference: "JOB-000101", name: "Export — orders",
      status: "FAILED", progress: 40, processed_units: 40, failed_units: 60,
      error_message: "Upstream timed out after 30s", duration_ms: 4200,
      finished_at: "2026-09-08T09:04:00Z",
    }),
    // The refused Retry: terminal, out of attempts — and therefore the row
    // that offers the grant instead, which is the §76 pair this page turns on.
    job({
      id: "job-spent", reference: "JOB-000102", name: "Import — customers",
      kind: "IMPORT", status: "FAILED", attempt: 3, max_attempts: 3,
      error_message: "Row 412: customer code does not exist",
      progress: 88, processed_units: 88, failed_units: 12, duration_ms: 91000,
    }),
    job({
      id: "job-running", reference: "JOB-000103", name: "Reindex — search",
      kind: "REINDEX", queue: "maintenance", status: "RUNNING",
      progress: 62, processed_units: 620, total_units: 1000,
    }),
    job({
      id: "job-done", reference: "JOB-000104", name: "Report — revenue",
      kind: "REPORT", queue: "exports", status: "SUCCEEDED",
      progress: 100, processed_units: 100, duration_ms: 2400,
      finished_at: "2026-09-08T09:01:00Z",
    }),
    job({
      id: "job-retrying", reference: "JOB-000105", name: "Email — digest",
      kind: "EMAIL", status: "RETRYING", attempt: 2,
      error_message: "Connection reset by the mail relay",
      progress: 30, processed_units: 30, failed_units: 70,
    }),
    job({
      id: "job-queued", reference: "JOB-000106", name: "Sync — devices",
      kind: "SYNC", status: "QUEUED", started_at: null,
      scheduled_for: "2026-09-08T10:00:00Z",
    }),
  );
}

seedJobs();

export function resetJobs(): void {
  seedJobs();
}

export function matchingJobs(url: URL): Record<string, unknown>[] {
  const term = (url.searchParams.get("q") ?? "").toLowerCase();
  const status = url.searchParams.get("status") ?? "";
  const queue = url.searchParams.get("queue") ?? "";
  return jobRows.filter((row) => {
    if (status && String(row["status"]) !== status) return false;
    if (queue && String(row["queue"]) !== queue) return false;
    if (term) {
      const haystack = [row["name"], row["reference"], row["error_message"]]
        .map((value) => (typeof value === "string" ? value.toLowerCase() : ""))
        .join(" ");
      if (!haystack.includes(term)) return false;
    }
    return true;
  });
}

/** Whether the fixture's reader may act — flipped by a test. */
export let jobsCanManage = true;

export function setJobsCanManage(value: boolean): void {
  jobsCanManage = value;
}
