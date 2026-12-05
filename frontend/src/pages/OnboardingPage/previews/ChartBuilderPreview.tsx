import { Card, Select, Segmented } from "antd";

import { ChartCard } from "@/components/ChartCard";
import { PageHeader } from "@/components/PageHeader";

import { PreviewStage } from "./PreviewStage";

const DATA = [
  { name: "Web", value: 720 },
  { name: "Phone", value: 310 },
  { name: "Partner", value: 210 },
  { name: "Retail", value: 160 },
];

/** The chart builder: the question as one bar, the real chart card drawing the answer. */
export default function ChartBuilderPreview() {
  return (
    <PreviewStage>
      <PageHeader title={<>Chart <em>builder</em></>} subtitle="Draft · not saved yet" />
      <Card size="small" className="nu-block">
        <div className="nx-ob-stage-bar">
          <Select value="Orders" options={[{ value: "Orders" }]} />
          <Select value="Count" options={[{ value: "Count" }]} />
          <span>by</span>
          <Select value="Channel" options={[{ value: "Channel" }]} />
          <Segmented value="Bar" options={["Bar", "Horizontal", "Pie", "Line"]} />
        </div>
      </Card>
      <div className="nx-ob-stage-gap" />
      <ChartCard id="onboarding-chart-builder" height={230} panel={{ kind: "bar", title: "Orders by channel", series: DATA }} />
    </PreviewStage>
  );
}
