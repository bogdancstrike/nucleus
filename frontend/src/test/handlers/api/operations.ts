/** Mocked API: jobs, logs, settings and feature flags. */

import { http, HttpResponse } from "msw";
import { byNewest, JOB_STATUSES, JOB_TERMINAL, jobRows, jobsCanManage, LOG_LEVELS, logRows, matchingJobs, matchingLogs } from "../../fixtures/logsAndJobs";
import { flag, flagRows, settingRows, settingsPage } from "../../fixtures/mailSettingsFlags";
import { echo } from "../../fixtures/session";

export const operationsHandlers = [
  http.get("/platform/admin/jobs/catalogue", ({ request }) =>
    echo(request, {
      fields: [
        { name: "status", label: "Status", kind: "enum" },
        { name: "kind", label: "Kind", kind: "enum" },
        { name: "queue", label: "Queue", kind: "enum" },
      ],
      default_columns: ["created_at", "reference", "name", "status", "progress", "attempt"],
      default_sort: "created_at",
      statuses: JOB_STATUSES.map((key) => ({
        key,
        count: jobRows.filter((row) => row["status"] === key).length,
      })),
      kinds: ["EXPORT", "IMPORT", "REPORT", "EMAIL", "MAINTENANCE", "SYNC", "REINDEX"],
      total: jobRows.length,
      can_manage: jobsCanManage,
    }),
  ),
  http.post("/platform/admin/jobs/:id/retry", ({ params, request }) => {
    const row = jobRows.find((item) => item["id"] === String(params["id"]));
    if (!row) return HttpResponse.json({ message: "not found" }, { status: 404 });
    // The fixture enforces the same rules, so a page that drew a button the
    // server refuses fails here rather than only in the end-to-end suite.
    if (!row["can_retry"]) {
      return HttpResponse.json(
        { error: "conflict", message: `${String(row["reference"])} cannot be retried.` },
        { status: 409 },
      );
    }
    row["attempt"] = Number(row["attempt"]) + 1;
    row["status"] = "QUEUED";
    row["progress"] = 0;
    row["error_message"] = null;
    row["finished_at"] = null;
    row["can_retry"] = false;
    row["can_cancel"] = true;
    return echo(request, row);
  }),
  http.put("/platform/admin/jobs/:id/attempts", async ({ params, request }) => {
    const row = jobRows.find((item) => item["id"] === String(params["id"]));
    if (!row) return HttpResponse.json({ message: "not found" }, { status: 404 });
    const body = (await request.json()) as Record<string, unknown>;
    const wanted = Number(body["max_attempts"]);
    // The same two rules the service applies: upward only, and bounded.
    if (wanted <= Number(row["max_attempts"]) || wanted > 10) {
      return HttpResponse.json(
        { error: "validation_error", message: "That grant was refused." },
        { status: 400 },
      );
    }
    row["max_attempts"] = wanted;
    row["can_retry"] =
      JOB_TERMINAL.includes(String(row["status"])) &&
      Number(row["attempt"]) < wanted;
    row["can_allow_attempts"] = false;
    return echo(request, row);
  }),
  http.post("/platform/admin/jobs/:id/cancel", ({ params, request }) => {
    const row = jobRows.find((item) => item["id"] === String(params["id"]));
    if (!row) return HttpResponse.json({ message: "not found" }, { status: 404 });
    if (!row["can_cancel"]) {
      return HttpResponse.json(
        { error: "conflict", message: `${String(row["reference"])} already finished.` },
        { status: 409 },
      );
    }
    row["status"] = "CANCELLED";
    row["finished_at"] = "2026-09-08T09:30:00Z";
    row["duration_ms"] = 1800000;
    row["can_cancel"] = false;
    row["can_retry"] = Number(row["attempt"]) < Number(row["max_attempts"]);
    return echo(request, row);
  }),
  http.get("/platform/admin/jobs/:id", ({ params, request }) => {
    const row = jobRows.find((item) => item["id"] === String(params["id"]));
    if (!row) return HttpResponse.json({ message: "not found" }, { status: 404 });
    return echo(request, {
      ...row,
      payload: { entity: "order", format: "csv" },
      result: row["status"] === "SUCCEEDED" ? { rows: 100, artifact: "exports/x.csv" } : null,
      log_lines: [
        { at: "2026-09-08T09:00:00Z", level: "INFO", message: "job accepted" },
        { at: "2026-09-08T09:00:02Z", level: "INFO", message: "processing 100 units" },
        // Narrowed rather than stringified: these rows are
        // `Record<string, unknown>`, and `String(anObject)` renders
        // "[object Object]" into a fixture the tests then assert against.
        ...(typeof row["error_message"] === "string"
          ? [{ at: "2026-09-08T09:00:09Z", level: "ERROR", message: row["error_message"] }]
          : []),
      ],
      log_truncated: false,
      scheduled_task_id: null,
      correlation_hint: String(row["reference"]),
    });
  }),
  http.get("/platform/admin/jobs", ({ request }) => {
    const url = new URL(request.url);
    const matched = matchingJobs(url);
    return echo(request, {
      items: matched,
      total: matched.length,
      page: 1,
      page_size: 25,
      pages: 1,
      sort: "created_at",
      order: "desc",
      facets: {
        queue: [...new Set(jobRows.map((row) => String(row["queue"])))].map((value) => ({
          value,
          count: jobRows.filter((row) => row["queue"] === value).length,
        })),
      },
      columns: ["created_at", "reference", "name", "status", "progress", "attempt"],
      can_manage: jobsCanManage,
    });
  }),
  http.get("/platform/admin/logs/catalogue", ({ request }) =>
    echo(request, {
      fields: [
        { name: "level", label: "Level", kind: "enum" },
        { name: "service", label: "Service", kind: "enum" },
        { name: "logger", label: "Logger", kind: "enum" },
        { name: "correlation_id", label: "Correlation ID", kind: "text" },
        { name: "status_code", label: "Status", kind: "number" },
      ],
      default_columns: ["logged_at", "level", "service", "logger", "message"],
      default_sort: "logged_at",
      // Every level, including CRITICAL at nought — the page must still offer
      // it, which is what `test_the_catalogue_offers_every_level` asserts on
      // the server and the component test asserts here.
      levels: LOG_LEVELS.map((key) => ({
        key,
        count: logRows.filter((row) => row["level"] === key).length,
      })),
      retention_days: 30,
      total: logRows.length,
    }),
  ),
  http.get("/platform/admin/logs/tail", ({ request }) => {
    const url = new URL(request.url);
    const matched = matchingLogs(url);
    // Oldest first, as the server sends it.
    const ordered = [...matched].sort((left, right) =>
      String(left["logged_at"]).localeCompare(String(right["logged_at"])),
    );
    const after = url.searchParams.get("after");
    const from = after ? ordered.findIndex((row) => row["id"] === after) + 1 : 0;
    const items = after ? ordered.slice(from) : ordered;
    return echo(request, {
      items,
      cursor: items.length > 0 ? items[items.length - 1]!["id"] : after,
      more: false,
    });
  }),
  http.post("/platform/admin/logs/prune", ({ request }) =>
    echo(request, { removed: 4, retention_days: 30, kept: logRows.length }),
  ),
  http.get("/platform/admin/logs/:id", ({ params, request }) => {
    const row = logRows.find((item) => item["id"] === String(params["id"]));
    if (!row) return HttpResponse.json({ message: "not found" }, { status: 404 });
    const correlation = row["correlation_id"];
    return echo(request, {
      ...row,
      context: { method: "GET", path: "/platform/api/me", route: "/api/me" },
      stack_trace: row["has_stack_trace"]
        ? "Traceback (most recent call last):\n  File \"src/api/records.py\", line 88\n    raise"
        : null,
      span_id: null,
      related: logRows.filter(
        (item) => item["id"] !== row["id"] && item["correlation_id"] === correlation,
      ),
    });
  }),
  http.get("/platform/admin/logs", ({ request }) => {
    const url = new URL(request.url);
    const matched = byNewest(matchingLogs(url));
    const facets = {
      service: [...new Set(logRows.map((row) => String(row["service"])))].map((value) => ({
        value,
        count: logRows.filter((row) => row["service"] === value).length,
      })),
    };
    return echo(request, {
      items: matched,
      total: matched.length,
      page: 1,
      page_size: 50,
      pages: 1,
      sort: "logged_at",
      order: "desc",
      facets,
      columns: ["logged_at", "level", "service", "logger", "message"],
    });
  }),
  http.get("/platform/admin/settings", ({ request }) => echo(request, settingsPage())),
  http.put("/platform/admin/settings/:key", async ({ params, request }) => {
    const body = (await request.json()) as Record<string, unknown>;
    const row = settingRows.find((item) => item["key"] === String(params["key"]));
    if (!row) return HttpResponse.json({ message: "not found" }, { status: 404 });
    if (body["reset"]) {
      row["value"] = row["default"];
      row["changed"] = false;
    } else {
      row["value"] = body["value"];
      row["changed"] = body["value"] !== row["default"];
    }
    return echo(request, row);
  }),
  http.get("/platform/admin/flags", ({ request }) => {
    const state = new URL(request.url).searchParams.get("state") ?? "";
    const items = flagRows.filter((item) =>
      state === "ON" ? item["enabled"] : state === "OFF" ? !item["enabled"] : true,
    );
    return echo(request, {
      items,
      total: items.length,
      counts: {
        total: flagRows.length,
        on: flagRows.filter((item) => item["enabled"]).length,
        partial: flagRows.filter((item) => item["partial"]).length,
        experimental: flagRows.filter((item) => item["experimental"]).length,
      },
      stages: ["BETA", "GA"],
      areas: [{ key: "work", label: "Work" }, { key: "data", label: "Data" }, { key: "platform", label: "Platform" }, { key: "custom", label: "Custom" }],
    });
  }),
  http.post("/platform/admin/flags", async ({ request }) => {
    const body = (await request.json()) as Record<string, unknown>;
    const text = (value: unknown) => (typeof value === "string" ? value : "");
    // Off, whatever was asked for — the server's rule.
    const created = flag({ key: text(body["key"]), name: text(body["name"]), enabled: false });
    flagRows.push(created);
    return HttpResponse.json(created, { status: 201 });
  }),
  http.put("/platform/admin/flags/:key", async ({ params, request }) => {
    const body = (await request.json()) as Record<string, unknown>;
    const row = flagRows.find((item) => item["key"] === String(params["key"]));
    if (!row) return HttpResponse.json({ message: "not found" }, { status: 404 });
    Object.assign(row, body);
    const percentage = Number(row["rollout_percentage"]);
    row["partial"] = Boolean(row["enabled"]) && percentage > 0 && percentage < 100;
    return echo(request, row);
  }),
  http.delete("/platform/admin/flags/:key", ({ params, request }) => {
    const at = flagRows.findIndex((item) => item["key"] === String(params["key"]));
    const row = flagRows[at];
    if (!row) return HttpResponse.json({ message: "not found" }, { status: 404 });
    if (row["enabled"]) {
      return HttpResponse.json({ message: "Turn it off first" }, { status: 409 });
    }
    flagRows.splice(at, 1);
    return echo(request, { deleted: true, key: row["key"] });
  }),
];
