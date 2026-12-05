import { fireEvent, screen, waitFor, within } from "@testing-library/react";
import { Route, Routes } from "react-router-dom";
import { afterEach, describe, expect, it } from "vitest";

import OnboardingPage from "@/pages/OnboardingPage";
import { OnboardingCard } from "@/components/onboarding/OnboardingCard";
import { EmptyGuide } from "@/components/onboarding/EmptyGuide";
import { EmptyState } from "@/components/EmptyState";
import { renderWithProviders } from "@/test/render";
import { resetOnboarding } from "@/test/handlers/onboarding";

afterEach(() => resetOnboarding());

function renderPage() {
  return renderWithProviders(
    <Routes><Route path="/onboarding" element={<OnboardingPage />} /></Routes>,
    { route: "/onboarding" },
  );
}

describe("OnboardingPage", () => {
  it("hides the Home checklist and brings it back", async () => {
    renderPage();
    fireEvent.click(await screen.findByTestId("hide-card"));
    expect(await screen.findByTestId("restore-card")).toBeInTheDocument();
    fireEvent.click(screen.getByTestId("restore-card"));
    expect(await screen.findByTestId("hide-card")).toBeInTheDocument();
  });

  it("is the tour, without the checklist that now lives on Home", async () => {
    renderPage();
    expect(await screen.findByTestId("guided-tour")).toBeInTheDocument();
    expect(screen.queryByTestId("onboarding-steps")).not.toBeInTheDocument();
  });
});

describe("OnboardingCard", () => {
  it("shows the next steps on Home and goes away when dismissed", async () => {
    renderWithProviders(<OnboardingCard />);
    const card = await screen.findByTestId("onboarding-card");
    expect(within(card).getByTestId("card-step-invite")).toBeInTheDocument();
    expect(within(card).queryByTestId("card-step-profile")).not.toBeInTheDocument();
    fireEvent.click(within(card).getByTestId("dismiss-onboarding"));
    await waitFor(() => expect(screen.queryByTestId("onboarding-card")).not.toBeInTheDocument());
  });

  it("is not shown once everything is done", async () => {
    resetOnboarding({ progress: { done: 4, total: 4, percent: 100 } });
    const { container } = renderWithProviders(<OnboardingCard />);
    await waitFor(() => expect(container.querySelector(".nx-ob-card")).toBeNull());
  });
});

describe("EmptyGuide", () => {
  it("explains an empty page and loads its sample data", async () => {
    renderWithProviders(<EmptyState title="No customers yet" guide="customer" />);
    const guide = screen.getByTestId("empty-guide-customer");
    expect(guide).toHaveTextContent("accounts you serve");
    fireEvent.click(await within(guide).findByTestId("load-sample"));
    expect(await screen.findByText(/Loaded 8 sample records/)).toBeInTheDocument();
  });

  it("says why sample data could not be loaded, and renders nothing for an unknown area", () => {
    renderWithProviders(<><EmptyGuide area="nothing" /><EmptyGuide area="workflow" /></>);
    expect(screen.queryByTestId("empty-guide-nothing")).not.toBeInTheDocument();
    expect(screen.getByText("Go there")).toBeInTheDocument();
    expect(screen.queryByTestId("load-sample")).not.toBeInTheDocument();
  });

  it("is left out of a compact empty state", () => {
    renderWithProviders(<EmptyState compact title="Nothing" guide="task" />);
    expect(screen.queryByTestId("empty-guide-task")).not.toBeInTheDocument();
  });
});
