import { Button, Segmented } from "antd";
import { SaveOutlined } from "@ant-design/icons";

import { InsightView } from "@/components/insights/InsightView";
import { PageHeader } from "@/components/PageHeader";
import "@/styles/insights.css";

// Each block is a node the insight engine (or you) writes: kpi, line, bar, leaderboard, map, callout…
const BLOCKS = [
  { type: "kpi", width: "third", label: "Late this week", data: { value: 46, delta: 18 } },
  { type: "kpi", width: "third", label: "On time", format: "percent", data: { value: 91, delta: -1.8 } },
  { type: "kpi", width: "third", label: "Hubs affected", data: { value: 4 } },
  { type: "line", width: "half", title: "Late deliveries per day", data: { categories: ["Mon", "Tue", "Wed", "Thu", "Fri", "Sat", "Sun"], series: [{ name: "This week", values: [3, 9, 8, 7, 6, 7, 6] }, { name: "Last week", values: [2, 3, 2, 4, 3, 2, 3] }] } },
  { type: "leaderboard", width: "half", title: "Worst hubs", data: { items: [{ title: "Lyon", value: 23 }, { title: "Milan", value: 11 }, { title: "Rotterdam", value: 7 }, { title: "Berlin", value: 5 }] } },
  { type: "map", title: "Late deliveries by hub", data: { measure: "Late deliveries", points: [
    { name: "Lyon", lat: 45.764, lon: 4.8357, value: 23 },
    { name: "Milan", lat: 45.4642, lon: 9.19, value: 11 },
    { name: "Rotterdam", lat: 51.9244, lon: 4.4777, value: 7 },
    { name: "Berlin", lat: 52.52, lon: 13.405, value: 5 },
  ] } },
  { type: "callout", tone: "warning", text: "Lyon’s carrier changed on Monday; late deliveries there tripled since. Ask the carrier for its new pickup times." },
];

export default function InsightsTemplate() {
  return (
    <div className="nx-ad">
      <PageHeader
        title={<>Late deliveries <em>this week</em></>}
        subtitle="Insight · Orders · generated today at 08:00"
        actions={<><Segmented aria-label="Compared with" options={["Last week", "Last month"]} /><Button type="primary" icon={<SaveOutlined />}>Save to a dashboard</Button></>}
      />
      <InsightView blocks={BLOCKS} />
    </div>
  );
}
