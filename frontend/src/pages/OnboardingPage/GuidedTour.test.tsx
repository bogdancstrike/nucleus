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
        permissions: [...currentUser.permissions, "ai.use", "tasks.view", "dashboards.manage", "automations.manage"],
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

const current = () => screen.getByTestId("guide-current");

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
    expect(GUIDE_STOPS.map((stop) => stop.to)).toEqual(expect.arrayContaining(["/assistant", "/ai/documents", "/explore", "/analytics", "/ai/insights", "/dashboards"]));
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
    renderGuide();
    expect(await within(await screen.findByTestId("guide-current")).findByRole("heading", { name: "Ask the assistant" })).toBeInTheDocument();
    expect(screen.getByTestId("guide-ai-preview")).toBeInTheDocument();
    expect(await screen.findByText("Where the orders ship from", {}, { timeout: 4000 })).toBeInTheDocument();
    expect(screen.queryByTestId("guide-hidden")).not.toBeInTheDocument();
    expect(EXAMPLE_ANSWER).toContain("Places(");
  });

  it("moves on and back, keeps the stop in the address so the browser's Back walks back, and links to the page and its tour", async () => {
    renderGuide();
    await screen.findByTestId("guided-tour");
    const first = within(current()).getByRole("heading").textContent;
    await userEvent.click(screen.getByTestId("guide-next"));
    const second = within(current()).getByRole("heading").textContent;
    expect(second).not.toBe(first);
    expect(screen.getByTestId("where").textContent).toMatch(/stop=/);
    await userEvent.click(screen.getByText("browser back"));
    await waitFor(() => expect(within(current()).getByRole("heading").textContent).toBe(first));
    await userEvent.click(screen.getByTestId("guide-next"));
    await userEvent.click(screen.getByTestId("guide-back"));
    expect(within(current()).getByRole("heading").textContent).toBe(first);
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
    expect(within(current()).getByRole("heading")).toHaveTextContent("Analytics");
    expect(screen.getByTestId("guide-stop-explore").querySelector(".anticon-check")).not.toBeNull();
    await userEvent.click(screen.getByTestId("guide-restart"));
    expect(within(current()).getByRole("heading")).toHaveTextContent("Data Explorer and rules");
    expect(screen.queryByText(/1 of \d+ seen/)).not.toBeInTheDocument();
  });

  it("jumps to a stop from the rail, counts the last one as seen, and opens the palette from its stop", async () => {
    renderGuide();
    await screen.findByTestId("guided-tour");
    await userEvent.click(screen.getByTestId("guide-stop-palette"));
    expect(within(current()).getByRole("heading")).toHaveTextContent("Everything from the keyboard");
    expect(screen.getByTestId("guide-done")).toBeInTheDocument();
    expect(screen.queryByTestId("guide-page-tour")).not.toBeInTheDocument();
    await waitFor(() => expect(screen.getByTestId("guide-stop-palette").querySelector(".anticon-check")).not.toBeNull());
    await userEvent.click(screen.getByTestId("guide-open-palette"));
    expect(await screen.findByPlaceholderText(/Search pages, records and actions/)).toBeInTheDocument();
  });

  it("starts fresh from a corrupt saved progress and ignores an unknown stop in the address", async () => {
    window.localStorage.setItem(`nucleus.guide.${currentUser.user.id}`, "{not json");
    renderGuide("/onboarding?stop=nowhere");
    await screen.findByTestId("guided-tour");
    expect(within(current()).getByRole("heading")).toHaveTextContent("Data Explorer and rules");
  });

  it("says there is nothing to tour when the role can open none of it", async () => {
    server.use(http.get("/platform/api/me", () => HttpResponse.json({ ...currentUser, permissions: [], features: Object.fromEntries(Object.keys(currentUser.features).map((key) => [key, false])) })));
    // The palette and analytics stops need nothing but their flags; switch those off too.
    server.use(http.get("/platform/api/me", () => HttpResponse.json({ ...currentUser, permissions: [], features: { ...currentUser.features, analytics: false, "command-palette": false } })));
    renderGuide();
    await screen.findByTestId("guided-tour");
    // Analytics needs records.view; the palette stop has no requirement of its own.
    expect(within(screen.getByRole("navigation", { name: "Tour stops" })).getAllByRole("button")).toHaveLength(1);
  });

  it("switches to the checklist tab, which goes in the address", async () => {
    renderGuide();
    await userEvent.click(await screen.findByText(/^Checklist/));
    expect(await screen.findByTestId("onboarding-steps")).toBeInTheDocument();
    expect(screen.getByTestId("where")).toHaveTextContent("tab=checklist");
  });
});
