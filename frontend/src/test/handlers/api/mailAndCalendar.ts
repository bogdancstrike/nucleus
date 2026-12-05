/** Mocked API: mail and the calendar. */

import { http, HttpResponse } from "msw";
import { calendarEvents, occurrence } from "../../fixtures/automationsAndCalendar";
import { mailMessage, mailThread, mailThreads } from "../../fixtures/mailSettingsFlags";
import { echo } from "../../fixtures/session";

export const mailCalendarHandlers = [
  http.get("/platform/api/mail/templates", ({ request }) =>
    echo(request, {
      items: [
        {
          code: "sla-breach",
          name: "SLA breach notice",
          description: "For a ticket that has run out of time.",
          category: "TRANSACTIONAL",
          subject: "About your ticket",
          body: "Dear {{ name }}, we are on it.",
          variables: ["name"],
        },
      ],
      total: 1,
    }),
  ),
  http.post("/platform/api/mail/templates", async ({ request }) => {
    const body = (await request.json()) as { code?: string; variables?: Record<string, string> };
    const known = body.variables ?? {};
    const fill = (text: string) =>
      text.replace(/\{\{\s*([a-z_]+)\s*\}\}/g, (whole, name: string) => known[name] ?? whole);
    return echo(request, {
      code: body.code ?? "",
      subject: fill("About your ticket"),
      body: fill("Dear {{ name }}, we are on it."),
      unfilled: "name" in known ? [] : ["name"],
    });
  }),
  http.post("/platform/api/mail/threads/bulk", async ({ request }) => {
    const body = (await request.json()) as {
      ids?: string[];
      action?: string;
      folder?: string;
      label?: string;
    };
    const chosen = mailThreads.filter((item) => (body.ids ?? []).includes(String(item["id"])));
    for (const thread of chosen) {
      if (body.action === "READ") thread["unread_count"] = 0;
      if (body.action === "UNREAD") thread["unread_count"] = 1;
      if (body.action === "STAR") thread["is_starred"] = true;
      if (body.action === "UNSTAR") thread["is_starred"] = false;
      if (body.action === "MOVE") thread["folder"] = body.folder;
      if (body.action === "LABEL") {
        thread["labels"] = [...new Set([...(thread["labels"] as string[]), body.label!])];
      }
    }
    return echo(request, { changed: chosen.length, action: body.action });
  }),
  http.get("/platform/api/mail/threads", ({ request }) => {
    const query = new URL(request.url).searchParams;
    const folder = query.get("folder") ?? "INBOX";
    const term = (query.get("q") ?? "").toLowerCase();
    const label = query.get("label") ?? "";
    const items = mailThreads.filter(
      (item) =>
        item["folder"] === folder &&
        (!term || String(item["subject"]).toLowerCase().includes(term)) &&
        (!label || (item["labels"] as string[]).includes(label)) &&
        (query.get("starred") !== "1" || item["is_starred"]) &&
        (query.get("unread") !== "1" || Number(item["unread_count"]) > 0),
    );
    const folders = [
      "INBOX", "OUTBOX", "SENT", "DRAFTS", "ARCHIVE", "SPAM", "TRASH",
    ].map((key) => {
      const own = mailThreads.filter((item) => item["folder"] === key);
      return {
        key,
        total: own.length,
        unread: own.reduce((sum, item) => sum + Number(item["unread_count"]), 0),
      };
    });
    const labels: Record<string, number> = {};
    for (const item of mailThreads.filter((entry) => entry["folder"] === folder)) {
      for (const key of item["labels"] as string[]) labels[key] = (labels[key] ?? 0) + 1;
    }
    return echo(request, {
      items,
      total: items.length,
      page: 1,
      page_size: 40,
      pages: 1,
      sort: "last_message_at",
      order: "desc",
      folder,
      folders,
      labels: Object.entries(labels).map(([key, count]) => ({ key, count })),
      priorities: ["LOW", "NORMAL", "HIGH"],
      movable: ["INBOX", "ARCHIVE", "SPAM", "TRASH"],
    });
  }),
  http.get("/platform/api/mail/threads/:id", ({ params, request }) => {
    const row = mailThreads.find((item) => item["id"] === String(params["id"]));
    if (!row) return HttpResponse.json({ message: "not found" }, { status: 404 });
    // Reading marks it read, exactly as the server does — which is what makes
    // the list's refetch worth asserting.
    if (new URL(request.url).searchParams.get("peek") !== "1") {
      row["unread_count"] = 0;
      for (const message of row["messages"] as Record<string, unknown>[]) {
        message["is_read"] = true;
      }
    }
    return echo(request, row);
  }),
  http.put("/platform/api/mail/threads/:id", async ({ params, request }) => {
    const body = (await request.json()) as Record<string, unknown>;
    const row = mailThreads.find((item) => item["id"] === String(params["id"]));
    if (!row) return HttpResponse.json({ message: "not found" }, { status: 404 });
    Object.assign(row, body);
    return echo(request, row);
  }),
  http.delete("/platform/api/mail/threads/:id", ({ params, request }) => {
    const row = mailThreads.find((item) => item["id"] === String(params["id"]));
    if (!row) return HttpResponse.json({ message: "not found" }, { status: 404 });
    if (row["folder"] === "TRASH") {
      mailThreads.splice(mailThreads.indexOf(row), 1);
      return echo(request, { deleted: true, folder: "TRASH", id: String(params["id"]) });
    }
    row["folder"] = "TRASH";
    return echo(request, { deleted: false, folder: "TRASH", id: String(params["id"]) });
  }),
  http.post("/platform/api/mail/messages", async ({ request }) => {
    const body = (await request.json()) as Record<string, unknown>;
    const send = Boolean(body["send"]);
    // Narrowed rather than stringified: `Record<string, unknown>` makes
    // `String(x)` render an object as "[object Object]", which is a fixture
    // that silently answers nonsense.
    const text = (value: unknown) => (typeof value === "string" ? value : "");
    const created = mailThread({
      id: `thread-${mailThreads.length + 1}`,
      subject: text(body["subject"]),
      folder: send ? "OUTBOX" : "DRAFTS",
      has_draft: !send,
      messages: [
        mailMessage({
          id: `msg-${mailThreads.length + 1}`,
          subject: text(body["subject"]),
          body: text(body["body"]),
          folder: send ? "OUTBOX" : "DRAFTS",
          is_draft: !send,
          sent_at: send ? "2026-09-08T09:00:00Z" : null,
        }),
      ],
    });
    mailThreads.push(created);
    return HttpResponse.json(created, { status: 201 });
  }),
  http.put("/platform/api/mail/messages/:id", async ({ request }) => {
    const body = (await request.json()) as Record<string, unknown>;
    const row = mailThreads.find((item) =>
      (item["messages"] as Record<string, unknown>[]).some(
        (message) => message["is_draft"],
      ),
    );
    if (!row) return HttpResponse.json({ message: "not found" }, { status: 404 });
    const draft = (row["messages"] as Record<string, unknown>[]).find(
      (message) => message["is_draft"],
    )!;
    if (body["subject"]) draft["subject"] = body["subject"];
    if (body["body"]) draft["body"] = body["body"];
    if (body["send"]) {
      draft["is_draft"] = false;
      draft["folder"] = "OUTBOX";
      row["folder"] = "OUTBOX";
      row["has_draft"] = false;
    }
    return echo(request, row);
  }),
  http.delete("/platform/api/mail/messages/:id", ({ request }) => {
    const at = mailThreads.findIndex((item) => item["has_draft"]);
    if (at >= 0) mailThreads.splice(at, 1);
    return echo(request, { deleted: true, id: "discarded" });
  }),
  http.get("/platform/api/calendar/events", ({ request }) => {
    const query = new URL(request.url).searchParams;
    const category = query.get("category") ?? "";
    const mine = query.get("mine") === "1";
    const items = calendarEvents.filter(
      (item) =>
        (!category || item["category"] === category) && (!mine || item["involves_me"]),
    );
    const byCategory: Record<string, number> = {};
    for (const item of items) {
      const key = String(item["category"]);
      byCategory[key] = (byCategory[key] ?? 0) + 1;
    }
    return echo(request, {
      from: query.get("from") ?? "",
      to: query.get("to") ?? "",
      items,
      total: items.length,
      counts: {
        total: items.length,
        mine: items.filter((item) => item["involves_me"]).length,
        awaiting_response: items.filter((item) => item["my_response"] === "NEEDS_ACTION")
          .length,
        by_category: byCategory,
      },
      categories: ["MEETING", "REVIEW", "DEADLINE", "TRAINING", "MAINTENANCE", "HOLIDAY"],
      statuses: ["CONFIRMED", "TENTATIVE", "CANCELLED"],
      responses: ["NEEDS_ACTION", "ACCEPTED", "TENTATIVE", "DECLINED"],
      can_manage: true,
    });
  }),
  http.get("/platform/api/calendar/events/:id", ({ params, request }) => {
    const row = calendarEvents.find((item) => item["event_id"] === String(params["id"]));
    if (!row) return HttpResponse.json({ message: "not found" }, { status: 404 });
    return echo(request, row);
  }),
  http.post("/platform/api/calendar/events", async ({ request }) => {
    const body = (await request.json()) as Record<string, unknown>;
    const created = occurrence({
      ...body,
      id: `event-${calendarEvents.length + 1}:new`,
      event_id: `event-${calendarEvents.length + 1}`,
    });
    calendarEvents.push(created);
    return HttpResponse.json(created, { status: 201 });
  }),
  http.put("/platform/api/calendar/events/:id", async ({ params, request }) => {
    const body = (await request.json()) as Record<string, unknown>;
    const row = calendarEvents.find((item) => item["event_id"] === String(params["id"]));
    if (!row) return HttpResponse.json({ message: "not found" }, { status: 404 });
    Object.assign(row, body);
    return echo(request, row);
  }),
  http.delete("/platform/api/calendar/events/:id", ({ params, request }) => {
    const at = calendarEvents.findIndex((item) => item["event_id"] === String(params["id"]));
    if (at >= 0) calendarEvents.splice(at, 1);
    return echo(request, { deleted: true, id: String(params["id"]) });
  }),
  http.post("/platform/api/calendar/events/:id/respond", async ({ params, request }) => {
    const body = (await request.json()) as { response?: string };
    const row = calendarEvents.find((item) => item["event_id"] === String(params["id"]));
    if (!row) return HttpResponse.json({ message: "not found" }, { status: 404 });
    row["my_response"] = body.response;
    return echo(request, row);
  }),
];
