import { Card } from "antd";

import type { HealthPoint } from "@/api/meta";
import { PageHeader } from "@/components/PageHeader";
import { StatusTag } from "@/components/StatusTag";
import { LatencyChart } from "@/components/health/LatencyChart";

import { PreviewStage } from "./PreviewStage";

const points = (base: number, spike?: number): HealthPoint[] =>
  Array.from({ length: 24 }, (_, i) => ({ at: new Date(Date.UTC(2026, 11, 1, i)).toISOString(), status: spike === i ? "DEGRADED" : "HEALTHY", latency_ms: base + ((i * 7) % 11) + (spike === i ? base * 3 : 0) }));

const SERVICES = [
  { name: "API", status: "HEALTHY", points: points(42) },
  { name: "Database", status: "HEALTHY", points: points(8) },
  { name: "Search", status: "DEGRADED", points: points(120, 20) },
  { name: "Mail", status: "HEALTHY", points: points(210) },
];

/** System health: each service's state beside the real latency chart. */
export default function HealthPreview() {
  return (
    <PreviewStage>
      <PageHeader title={<>System <em>health</em></>} subtitle="3 of 4 services healthy · Search degraded since 20:00" />
      <div className="nx-ob-stage-two">
        {SERVICES.map((service) => (
          <Card key={service.name} size="small" className="nu-block" title={service.name} extra={<StatusTag status={service.status} />}>
            <LatencyChart points={service.points} height={70} detailed label={`${service.name} latency`} />
          </Card>
        ))}
      </div>
    </PreviewStage>
  );
}
