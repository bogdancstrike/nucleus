/**
 * `/onboarding` — Getting started (§38).
 *
 * Two halves, one per tab, the tab in the address:
 *
 * - **A tour of Nucleus** — the parts worth knowing (the assistant and its
 *   rich answers, Ask your documents, the Data Explorer's rules, Analytics,
 *   Insights, dashboards, tasks, workflows, the palette), one stop at a time,
 *   each linking to its page and to that page's own tour. Stops the reader's
 *   role cannot open are left out; progress is kept per person; Back walks back.
 * - **Checklist** — the steps for this person's role, most ticking themselves
 *   off; administrators also get sample data per area.
 */
import { Button, Segmented } from "antd";

import { usePageCommands } from "@/commands/CommandContext";
import { PageHeader, useUrlParam } from "@/framework";
import "@/styles/onboarding.css";
import "@/styles/genui.css";

import { Checklist, useChecklist } from "./Checklist";
import { GuidedTour } from "./GuidedTour";
import { useGuide } from "./useGuide";

const ROLE: Record<string, string> = { ADMINISTRATOR: "an administrator", MANAGER: "a manager", OPERATOR: "an operator", ANALYST: "an analyst", VIEWER: "a viewer" };
const TABS = ["tour", "checklist"] as const;

export default function OnboardingPage() {
  const model = useChecklist();
  const guide = useGuide();
  const [tab, setTab] = useUrlParam<(typeof TABS)[number]>("tab", { fallback: "tour", allowed: TABS, place: true });
  const data = model.checklist.data;

  usePageCommands("onboarding", [
    { id: "onboarding.tour", label: "Show the tour of Nucleus", keywords: "onboarding guide tour getting started", run: () => setTab("tour") },
    { id: "onboarding.open", label: "Show my getting-started checklist", keywords: "onboarding checklist setup first steps", run: () => setTab("checklist") },
  ]);

  const role = data ? (ROLE[data.role] ?? data.role.toLowerCase()) : "you";
  return (
    <div className="nx-ob-page">
      <PageHeader
        title={<>Getting <em>started</em></>}
        subtitle={`A short tour of what Nucleus does, and the first steps for ${role}.`}
        actions={data && (data.dismissed ? (
          <Button onClick={() => model.card.mutate(false)} loading={model.card.isPending} data-testid="restore-card">Show on Home again</Button>
        ) : (
          <Button onClick={() => model.card.mutate(true)} loading={model.card.isPending} data-testid="hide-card">Hide from Home</Button>
        ))}
      />
      <Segmented
        className="nx-ob-tabs"
        value={tab}
        onChange={(value) => setTab(value as (typeof TABS)[number])}
        options={[
          { value: "tour", label: `A tour of Nucleus · ${guide.available.length} stops` },
          { value: "checklist", label: data ? `Checklist · ${data.progress.done} of ${data.progress.total}` : "Checklist" },
        ]}
        data-testid="onboarding-tabs"
      />
      {tab === "tour" ? <GuidedTour guide={guide} /> : <Checklist model={model} />}
    </div>
  );
}
