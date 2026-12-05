import { useState } from "react";

import type { WorkflowGraph } from "@/api/workflowGraph";
import { WorkflowCanvas } from "@/components/workflows/WorkflowCanvas";
import { PageHeader } from "@/components/PageHeader";
import "@/styles/workflows.css";

import { PreviewStage } from "./PreviewStage";

const node = (id: string, type: WorkflowGraph["nodes"][number]["type"], x: number, y: number) => ({ id, type, position: { x, y }, data: {} });

const GRAPH: WorkflowGraph = {
  nodes: [node("t", "trigger", 0, 120), node("b", "branch", 300, 120), node("a", "action", 600, 20), node("r", "action", 600, 220)],
  edges: [
    { id: "e1", source: "t", port: "out", target: "b" },
    { id: "e2", source: "b", port: "true", target: "a" },
    { id: "e3", source: "b", port: "false", target: "r" },
  ],
};

const SUMMARIES = {
  t: { title: "An order is updated", detail: "Orders · discount changes" },
  b: { title: "Discount above 15%?", detail: "discount > 15" },
  a: { title: "Ask the sales lead", detail: "Approval · waits up to 2 days" },
  r: { title: "Confirm the order", detail: "Email the customer" },
};

/** A workflow on the real canvas: a trigger, a branch and two actions. */
export default function WorkflowPreview() {
  const [selected, setSelected] = useState<string | null>(null);
  return (
    <PreviewStage>
      <PageHeader title={<>Big discounts <em>need a lead</em></>} subtitle="Workflow · published · ran 214 times" />
      <div className="nx-ob-live-canvas">
        <WorkflowCanvas graph={GRAPH} onChange={() => undefined} selected={selected} onSelect={setSelected} summaries={SUMMARIES} problems={{}} readOnly />
      </div>
    </PreviewStage>
  );
}
