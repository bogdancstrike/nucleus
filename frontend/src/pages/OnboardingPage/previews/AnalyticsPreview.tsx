import { Segmented } from "antd";

import { ChartCard } from "@/components/ChartCard";
import { PageHeader } from "@/components/PageHeader";
import { StatCard } from "@/components/StatCard";

import { PreviewStage } from "./PreviewStage";

const MONTHS = ["Jul", "Aug", "Sep", "Oct", "Nov", "Dec"];

/** Analytics: the real stat cards and chart cards over a period. */
export default function AnalyticsPreview() {
  return (
    <PreviewStage>
      <PageHeader title="Analytics" subtitle="Orders · last 6 months, against the 6 before" actions={<Segmented value="6 months" options={["30 days", "6 months", "12 months"]} />} />
      <div className="nx-ob-stage-stats">
        <StatCard label="Revenue" value={482300} unit="EUR" trend="up" polarity="up_is_good" changePercent={12} previous={429100} />
        <StatCard label="Orders" value={1240} trend="up" polarity="up_is_good" changePercent={6} previous={1170} />
        <StatCard label="Average order" value={79} unit="EUR" trend="down" polarity="up_is_good" changePercent={4} previous={82} />
      </div>
      <div className="nx-ob-stage-two">
        <ChartCard id="onboarding-analytics" height={200} panel={{ kind: "area", title: "Revenue by month (k€)", series: MONTHS.map((name, i) => ({ name, value: [310, 352, 401, 429, 455, 482][i]! })) }} />
        <ChartCard id="onboarding-analytics-mix" height={200} panel={{ kind: "pie", title: "Orders by channel", series: [{ name: "Web", value: 720 }, { name: "Phone", value: 310 }, { name: "Partner", value: 210 }] }} />
      </div>
    </PreviewStage>
  );
}
