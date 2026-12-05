import { screen, waitFor, within } from "@testing-library/react";
import userEvent from "@testing-library/user-event";
import { HttpResponse, http } from "msw";
import { Route, Routes, useLocation, useNavigate } from "react-router-dom";
import { afterEach, describe, expect, it, vi } from "vitest";

import { CommandPalette } from "@/components/CommandPalette";
import { currentUser } from "@/test/handlers";
import { renderWithProviders } from "@/test/render";
import { server } from "@/test/server";

import OnboardingPage from ".";
import { EXAMPLE_ANSWER } from "./AiPreview";
import { EXAMPLES } from "./examples";
import { GUIDE_STOPS, hasTour, requirementFor } from "./stops";

vi.mock("echarts-for-react", () => ({ default: () => <div data-testid="echarts" /> }));

/**
 * The tour of Nucleus on /onboarding.
 *
 * The fixture reader holds records.view but not ai.use, tasks.view,
 * dashboards.manage or automations.manage — so the AI, dashboard, task and
 * workflow stops are left out for them, and `asEveryone` grants the rest.
 */
const asEveryone = () =>
  server.use(
    http.get("/platform/api/me", () =>
      HttpResponse.json({
        ...currentUser,
        permissions: [...currentUser.permissions, "ai.use", "tasks.view", "dashboards.manage", "automations.manage", "reports.view", "records.export", "reports.manage", "calendar.view", "chat.use", "files.view", "roles.manage", "audit.view"],
        features: { ...currentUser.features, "ai-assistant": true, "ai-documents": true, "ai-insights": true, analytics: true, workflows: true },
      }),
    ),
  );

function Where() {
  const location = useLocation();
  const navigate = useNavigate();
  return (
    <>
      <span data-testid="where">{location.pathname + location.search}</span>
      <button onClick={() => navigate(-1)}>browser back</button>
    </>
  );
}

function renderGuide(route = "/onboarding") {
  return renderWithProviders(
    <>
      <Where />
      <CommandPalette />
      <Routes>
        <Route path="/onboarding" element={<OnboardingPage />} />
        <Route path="*" element={<div>another page</div>} />
      </Routes>
    </>,
    { route },
  );
}


afterEach(() => window.localStorage.clear());

describe("the stops", () => {
  it("take their permission and flag from the navigation, and know which pages have a tour", () => {
    const byKey = Object.fromEntries(GUIDE_STOPS.map((stop) => [stop.key, stop]));
    expect(requirementFor(byKey["assistant"]!)).toEqual({ permission: "ai.use", feature: "ai-assistant" });
    expect(requirementFor(byKey["dashboards"]!)).toEqual({ permission: "dashboards.manage", feature: "dashboard-builder" });
    expect(requirementFor(byKey["palette"]!)).toEqual({ permission: undefined, feature: undefined });
    expect(hasTour(byKey["explore"]!)).toBe(true);
    expect(hasTour(byKey["palette"]!)).toBe(false);
  });

  it("cover the parts the guide promises", () => {
    expect(GUIDE_STOPS.map((stop) => stop.to)).toEqual(expect.arrayContaining([
      "/assistant", "/explore", "/customers", "/analytics", "/ai/insights", "/dashboards", "/reports",
      "/workflows", "/approvals", "/kanban", "/notifications", "/maps", "/exports", "/admin", "/find/global",
      "/charts/builder", "/calendar", "/admin/forms", "/chat", "/files", "/activity", "/admin/roles", "/admin/audit", "/admin/health",
    ]));
  });

  it("each say what the feature does, when to use it and give an example", () => {
    for (const stop of GUIDE_STOPS) {
      expect(stop.why.length, stop.key).toBeGreaterThan(40);
      expect(stop.when.length, stop.key).toBeGreaterThan(20);
      expect(stop.example.length, stop.key).toBeGreaterThan(30);
    }
    expect(new Set(GUIDE_STOPS.map((stop) => stop.key)).size).toBe(GUIDE_STOPS.length);
  });

  it("are at least twenty-five, and every one has a live preview or example answers", () => {
    expect(GUIDE_STOPS.length).toBeGreaterThanOrEqual(25);
    for (const stop of GUIDE_STOPS) expect(Boolean(stop.preview || stop.answers?.length), stop.key).toBe(true);
    const previews = GUIDE_STOPS.flatMap((stop) => (stop.preview ? [stop.preview] : []));
    expect(new Set(previews).size, "no preview is used twice").toBe(previews.length);
  });

  it("read each page's requirement from the navigation", () => {
    expect(requirementFor(GUIDE_STOPS.find((stop) => stop.key === "admin")!).permission).toBe("admin.access");
  });

  it("give the assistant several interactive example answers", () => {
    const assistant = GUIDE_STOPS.find((stop) => stop.key === "assistant")!;
    expect(assistant.answers).toEqual(expect.arrayContaining(["calculator", "form", "dashboard", "places", "charts"]));
    expect(EXAMPLES.calculator.text).toMatch(/\$tickets = .*Slider\(.*NumberField\(.*Metric\(.*Meter\(/s);
    expect(EXAMPLES.form.text).toContain("Form(");
    expect(EXAMPLES.dashboard.text).toContain("Dashboard(");
    expect(EXAMPLES.places.text).toContain("Places(");
    expect(EXAMPLES.map.text).toContain("Map(");
  });
});

describe("the tour of Nucleus", () => {
  it("leaves out the stops the reader's role cannot open, and says how many", async () => {
    renderGuide();
    expect(await screen.findByTestId("guided-tour")).toBeInTheDocument();
    const rail = screen.getByRole("navigation", { name: "Tour stops" });
    expect(within(rail).queryByText("Ask the assistant")).not.toBeInTheDocument();
    expect(within(rail).getByText("Data Explorer and rules")).toBeInTheDocument();
    expect(screen.getByTestId("guide-hidden")).toHaveTextContent(/stops are left out/);
  });

  it("opens on the assistant with an example rich answer for a reader who may use it", async () => {
    asEveryone();
    server.use(http.get("https://en.wikipedia.org/*", () => HttpResponse.json({}, { status: 404 })));
    renderGuide();
    expect(await screen.findByText("Ask the assistant", { selector: "h2" })).toBeInTheDocument();
    expect(screen.getByTestId("guide-ai-preview")).toBeInTheDocument();
    expect(screen.getByTestId("guide-ai-preview")).toHaveAttribute("data-example", "calculator");
    expect(screen.getByTestId("guide-preview-question")).toHaveTextContent(EXAMPLES.calculator.question);
    expect(await screen.findByText("Your assumptions", {}, { timeout: 4000 })).toBeInTheDocument();
    await userEvent.click(within(screen.getByTestId("guide-preview-pick")).getByText("Places"));
    expect(screen.getByTestId("guide-ai-preview")).toHaveAttribute("data-example", "places");
    expect(await screen.findByText("European offices", {}, { timeout: 4000 })).toBeInTheDocument();
    await userEvent.click(within(screen.getByTestId("guide-preview-pick")).getByText("Form"));
    expect(await screen.findByText("New equipment request", {}, { timeout: 4000 })).toBeInTheDocument();
    expect(screen.queryByTestId("guide-hidden")).not.toBeInTheDocument();
    expect(EXAMPLE_ANSWER).toContain("BarChart(");
  });

  it("moves on and back, keeps the stop in the address so the browser's Back walks back, and links to the page and its tour", async () => {
    renderGuide();
    await screen.findByTestId("guided-tour");
    const first = screen.getByTestId("guide-stop-title").textContent;
    await userEvent.click(screen.getByTestId("guide-next"));
    const second = screen.getByTestId("guide-stop-title").textContent;
    expect(second).not.toBe(first);
    expect(screen.getByTestId("where").textContent).toMatch(/stop=/);
    await userEvent.click(screen.getByText("browser back"));
    await waitFor(() => expect(screen.getByTestId("guide-stop-title").textContent).toBe(first));
    await userEvent.click(screen.getByTestId("guide-next"));
    await userEvent.click(screen.getByTestId("guide-back"));
    expect(screen.getByTestId("guide-stop-title").textContent).toBe(first);
    expect(screen.getByTestId("guide-back")).toBeDisabled();
    expect(screen.getByTestId("guide-page-tour")).toHaveAttribute("href", "/explore?tour=1");
    await userEvent.click(screen.getByTestId("guide-open"));
    expect(await screen.findByText("another page")).toBeInTheDocument();
    expect(screen.getByTestId("where")).toHaveTextContent("/explore");
  });

  it("remembers what was seen, resumes at the first stop not seen, and starts over on request", async () => {
    const { unmount } = renderGuide();
    await screen.findByTestId("guided-tour");
    await userEvent.click(screen.getByTestId("guide-next"));
    expect(screen.getByText(/1 of \d+ seen/)).toBeInTheDocument();
    unmount();

    renderGuide();
    await screen.findByTestId("guided-tour");
    expect(screen.getByTestId("guide-stop-title")).toHaveTextContent("Records");
    expect(screen.getByTestId("guide-stop-explore").querySelector(".anticon-check")).not.toBeNull();
    await userEvent.click(screen.getByTestId("guide-restart"));
    expect(screen.getByTestId("guide-stop-title")).toHaveTextContent("Data Explorer and rules");
    expect(screen.queryByText(/1 of \d+ seen/)).not.toBeInTheDocument();
  });

  it("jumps to a stop from the rail, counts the last one as seen, and opens the palette from its stop", async () => {
    renderGuide();
    await screen.findByTestId("guided-tour");
    await userEvent.click(screen.getByTestId("guide-stop-health"));
    expect(screen.getByTestId("guide-stop-title")).toHaveTextContent("System health");
    expect(screen.getByTestId("guide-done")).toBeInTheDocument();
    await waitFor(() => expect(screen.getByTestId("guide-stop-health").querySelector(".anticon-check")).not.toBeNull());
    await userEvent.click(screen.getByTestId("guide-stop-palette"));
    expect(screen.getByTestId("guide-stop-title")).toHaveTextContent("Everything from the keyboard");
    expect(screen.getByTestId("guide-when")).toHaveTextContent("fastest way");
    expect(screen.getByTestId("guide-example")).toHaveTextContent("TSK-00042");
    expect(screen.queryByTestId("guide-page-tour")).not.toBeInTheDocument();
    await userEvent.click(screen.getByTestId("guide-open-palette"));
    // The preview draws the palette too; opening it adds the real one.
    await waitFor(() => expect(screen.getAllByPlaceholderText(/Search pages, records and actions/)).toHaveLength(2));
  });

  it("starts fresh from a corrupt saved progress and ignores an unknown stop in the address", async () => {
    window.localStorage.setItem(`nucleus.guide.${currentUser.user.id}`, "{not json");
    renderGuide("/onboarding?stop=nowhere");
    await screen.findByTestId("guided-tour");
    expect(screen.getByTestId("guide-stop-title")).toHaveTextContent("Data Explorer and rules");
  });

  it("says there is nothing to tour when the role can open none of it", async () => {
    server.use(http.get("/platform/api/me", () => HttpResponse.json({ ...currentUser, permissions: [], features: Object.fromEntries(Object.keys(currentUser.features).map((key) => [key, false])) })));
    // The palette and analytics stops need nothing but their flags; switch those off too.
    server.use(http.get("/platform/api/me", () => HttpResponse.json({ ...currentUser, permissions: [], features: { ...currentUser.features, analytics: false, "command-palette": false } })));
    renderGuide();
    await screen.findByTestId("guided-tour");
    // Only the stops whose pages need no permission are left.
    const shown = within(screen.getByRole("navigation", { name: "Tour stops" })).getAllByRole("button").map((button) => button.textContent);
    expect(shown.some((text) => text?.includes("Data Explorer"))).toBe(false);
    expect(shown.some((text) => text?.includes("Notifications"))).toBe(true);
  });

  it("is the whole page: there is no checklist tab any more", async () => {
    renderGuide();
    await screen.findByTestId("guided-tour");
    expect(screen.queryByTestId("onboarding-tabs")).not.toBeInTheDocument();
    expect(screen.queryByText(/^Checklist/)).not.toBeInTheDocument();
  });
});
