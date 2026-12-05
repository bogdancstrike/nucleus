import { Card, Timeline, Tooltip } from "antd";

import { PageHeader } from "@/components/PageHeader";
import { StatusTag } from "@/components/StatusTag";

// Ninety days per service; a day is "DOWN", "DEGRADED" or "UP".
const days = (bad: Record<number, string>) => Array.from({ length: 90 }, (_, i) => bad[i] ?? "UP");
const SERVICES = [
  { name: "API", status: "HEALTHY", uptime: "99.98%", days: days({ 41: "DEGRADED" }) },
  { name: "Search", status: "DEGRADED", uptime: "99.71%", days: days({ 12: "DOWN", 88: "DEGRADED", 89: "DEGRADED" }) },
  { name: "Mail", status: "HEALTHY", uptime: "100%", days: days({}) },
  { name: "File storage", status: "HEALTHY", uptime: "99.95%", days: days({ 63: "DEGRADED" }) },
];
const COLOUR: Record<string, string> = { UP: "var(--nu-success)", DEGRADED: "var(--nu-warning)", DOWN: "var(--nu-danger)" };

function Uptime({ values }: { values: string[] }) {
  return (
    <div style={{ display: "grid", gridTemplateColumns: "repeat(90, 1fr)", gap: 2, height: 28 }} role="img" aria-label={`${values.filter((v) => v !== "UP").length} days with trouble in the last 90`}>
      {values.map((value, i) => (
        <Tooltip key={i} title={`${90 - i} days ago · ${value.toLowerCase()}`}>
          <span style={{ background: COLOUR[value], borderRadius: 2 }} />
        </Tooltip>
      ))}
    </div>
  );
}

export default function StatusPageTemplate() {
  return (
    <div className="nx-ad">
      <PageHeader title={<>System <em>status</em></>} subtitle="Search is slower than usual — we are on it" tag={<StatusTag status="DEGRADED" />} />
      {SERVICES.map((service) => (
        <Card key={service.name} size="small" title={service.name} extra={<><StatusTag status={service.status} /> {service.uptime} uptime</>}>
          <Uptime values={service.days} />
        </Card>
      ))}
      <Card title="Incidents">
        <Timeline items={[
          { color: "orange", children: <><b>Search is slow</b> · today 20:00 — indexing fell behind after a deploy; a re-index is running.</> },
          { color: "green", children: <><b>Resolved: search unavailable</b> · 78 days ago, 14 minutes — a full disk on one node.</> },
          { color: "green", children: <><b>Resolved: API errors</b> · 49 days ago, 6 minutes — a bad configuration, rolled back.</> },
        ]} />
      </Card>
    </div>
  );
}
