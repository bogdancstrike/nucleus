/**
 * `/onboarding` — Getting started (§38): a tour of Nucleus.
 *
 * The parts worth knowing — the assistant and its rich answers (calculators,
 * forms, dashboards, places, charts), Ask your documents, Insights with maps,
 * the Data Explorer's rules, saved searches, Analytics, reports, maps,
 * dashboards and widgets, kanban, workflows and approvals, notifications,
 * imports and exports, the palette and, for administrators, the admin areas —
 * one stop at a time. Each says what the feature does, when to use it and an
 * example, and links to its page and to that page's own tour. Stops the
 * reader's role cannot open are left out; progress is kept per person; the
 * stop is in the address, so Back walks back.
 *
 * The role's checklist lives on Home (`OnboardingCard`); this page keeps the
 * switch that shows or hides it there.
 */
import { Button } from "antd";

import { usePageCommands } from "@/commands/CommandContext";
import { PageHeader } from "@/framework";
import "@/styles/onboarding.css";
import "@/styles/genui.css";

import { GuidedTour } from "./GuidedTour";
import { useGuide } from "./useGuide";
import { useHomeCard } from "./useHomeCard";

export default function OnboardingPage() {
  const model = useHomeCard();
  const guide = useGuide();
  const data = model.checklist.data;

  usePageCommands("onboarding", [
    { id: "onboarding.restart", label: "Start the tour of Nucleus over", keywords: "onboarding guide tour getting started", run: guide.reset },
  ]);

  return (
    <div className="nx-ob-page">
      <PageHeader
        title={<>Getting <em>started</em></>}
        subtitle={`A tour of what Nucleus does — ${guide.available.length} stops, each with when to use it and an example.`}
        actions={data && (data.dismissed ? (
          <Button onClick={() => model.card.mutate(false)} loading={model.card.isPending} data-testid="restore-card">Show the checklist on Home</Button>
        ) : (
          <Button onClick={() => model.card.mutate(true)} loading={model.card.isPending} data-testid="hide-card">Hide the checklist from Home</Button>
        ))}
      />
      <GuidedTour guide={guide} />
    </div>
  );
}
