/** Mocked API: the area handler sets, then integrations. */

import { assistantHandlers } from "@/test/handlers/assistant";
import { assistantLibraryHandlers } from "@/test/handlers/assistantLibrary";
import { collabHandlers } from "@/test/handlers/collab";
import { decisionHandlers } from "@/test/handlers/decisions";
import { developerHandlers } from "@/test/handlers/developers";
import { flagHandlers } from "@/test/handlers/flags";
import { insightsHandlers } from "@/test/handlers/insights";
import { knowledgeHandlers } from "@/test/handlers/knowledge";
import { onboardingHandlers } from "@/test/handlers/onboarding";
import { planningHandlers } from "@/test/handlers/planning";
import { recordsAnalyticsHandlers } from "@/test/handlers/recordsAnalytics";
import { workflowHandlers } from "@/test/handlers/workflows";
import { http, HttpResponse } from "msw";
import { integrationOf, integrationRows, REDACTION, visibleConfiguration } from "../../fixtures/clientsAndIntegrations";
import { echo, text } from "../../fixtures/session";

export const integrationHandlers = [
  ...recordsAnalyticsHandlers,
  ...collabHandlers,
  ...assistantHandlers,
  ...assistantLibraryHandlers,
  ...knowledgeHandlers,
  ...decisionHandlers,
  ...insightsHandlers,
  ...planningHandlers,
  ...workflowHandlers,
  ...onboardingHandlers,
  ...developerHandlers,
  ...flagHandlers,
  http.get("/platform/admin/integrations/catalogue", ({ request }) => {
    const states = ["NOT_CONFIGURED", "DISCONNECTED", "CONNECTED", "ERROR"];
    return echo(request, {
      fields: [{ name: "name", label: "Name", kind: "text" }],
      default_columns: ["name", "category", "state", "last_connected_at"],
      categories: [
        "MESSAGING", "ISSUE_TRACKING", "SOURCE_CONTROL", "CRM", "PAYMENTS",
        "EMAIL", "STORAGE", "ANALYTICS", "ALERTING", "IDENTITY",
      ].map((key) => ({
        key,
        count: integrationRows.filter((row) => row["category"] === key).length,
      })),
      // Counted on the derived state, so the chips agree with the rows.
      states: states.map((key) => ({
        key,
        count: integrationRows.filter((row) => row["state"] === key).length,
      })),
      total: integrationRows.length,
      needing_attention: integrationRows.filter(
        (row) => row["enabled"] && row["state"] !== "CONNECTED",
      ).length,
      redacted: REDACTION,
    });
  }),
  http.put("/platform/admin/integrations/:id/enabled", async ({ params, request }) => {
    const row = integrationRows.find((item) => item["id"] === String(params["id"]));
    if (!row) return HttpResponse.json({ message: "not found" }, { status: 404 });
    const body = (await request.json()) as Record<string, unknown>;
    const wanted = Boolean(body["enabled"]);
    // The same refusal the service makes: switching on something that cannot
    // work produces a failure with no cause to find.
    if (wanted && (row["missing_settings"] as string[]).length > 0) {
      return HttpResponse.json(
        {
          error: "validation_error",
          message: `${text(row["name"])} still needs ${(row["missing_settings"] as string[]).join(", ")}.`,
          details: { missing_settings: row["missing_settings"] },
        },
        { status: 400 },
      );
    }
    row["enabled"] = wanted;
    if (!wanted) {
      row["status"] = "DISCONNECTED";
      row["state"] = "DISCONNECTED";
    }
    return echo(request, row);
  }),
  http.post("/platform/admin/integrations/:id/check", ({ params, request }) => {
    const row = integrationRows.find((item) => item["id"] === String(params["id"]));
    if (!row) return HttpResponse.json({ message: "not found" }, { status: 404 });
    const missing = row["missing_settings"] as string[];
    return echo(request, {
      ...row,
      configured: missing.length === 0,
      missing_settings: missing,
      // Never true here, and never true in the service either.
      reached_provider: false,
      checked_at: "2026-09-08T10:00:00Z",
      note:
        missing.length === 0
          ? `Every required setting is present. This does not contact ${text(row["provider"])} — replace \`services/integrations.check\` with the provider's own ping to make it a real connection test.`
          : `${missing.join(", ")} must be set before ${text(row["provider"])} can be reached.`,
    });
  }),
  http.get("/platform/admin/integrations/:id", ({ params, request }) => {
    const row = integrationRows.find((item) => item["id"] === String(params["id"]));
    if (!row) return HttpResponse.json({ message: "not found" }, { status: 404 });
    const configuration = row["configuration"] as Record<string, unknown>;
    return echo(request, {
      ...row,
      configuration: visibleConfiguration(row),
      redacted_settings: Object.keys(configuration)
        .filter((name) => /(secret|token|password|key|credential)/i.test(name) && configuration[name])
        .sort(),
    });
  }),
  http.put("/platform/admin/integrations/:id", async ({ params, request }) => {
    const index = integrationRows.findIndex((item) => item["id"] === String(params["id"]));
    if (index < 0) return HttpResponse.json({ message: "not found" }, { status: 404 });
    const body = (await request.json()) as Record<string, unknown>;
    const incoming = (body["configuration"] ?? {}) as Record<string, unknown>;
    const merged = { ...(integrationRows[index]!["configuration"] as Record<string, unknown>) };
    for (const [name, value] of Object.entries(incoming)) {
      // The redaction coming back means "leave it alone" — otherwise showing a
      // masked token once destroys it.
      if (value === REDACTION) continue;
      if (value === null || (typeof value === "string" && !value.trim())) delete merged[name];
      else merged[name] = value;
    }
    integrationRows[index] = integrationOf({ ...integrationRows[index], configuration: merged });
    return echo(request, {
      ...integrationRows[index],
      configuration: visibleConfiguration(integrationRows[index]),
      redacted_settings: Object.keys(merged)
        .filter((name) => /(secret|token|password|key|credential)/i.test(name) && merged[name])
        .sort(),
    });
  }),
  http.get("/platform/admin/integrations", ({ request }) => {
    const url = new URL(request.url);
    const term = (url.searchParams.get("q") ?? "").toLowerCase();
    const category = url.searchParams.get("category") ?? "";
    const matched = integrationRows.filter((row) => {
      if (category && row["category"] !== category) return false;
      if (!term) return true;
      return [row["name"], row["provider"]]
        .map((value) => text(value).toLowerCase())
        .join(" ")
        .includes(term);
    });
    return echo(request, {
      items: matched,
      total: matched.length,
      page: 1,
      page_size: 100,
      pages: 1,
      sort: "name",
      order: "asc",
      facets: {},
      columns: ["name", "category", "state", "last_connected_at"],
    });
  }),
];
