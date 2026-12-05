/**
 * AI chart: an OpenUI program the assistant composed once from a description.
 * Its Query() calls run in this browser as the viewer, every time it is drawn —
 * so the numbers are today's, and only what this viewer may read.
 */
import { Skeleton } from "antd";
import { Suspense, lazy } from "react";

import type { DashboardWidget } from "@/api/dashboards";

const GenUiBlock = lazy(() => import("@/components/genui/GenUiBlock"));

export function AiChartBody({ widget }: { widget: DashboardWidget }) {
  return (
    <div className="nx-genui-wchart" data-testid="ai-chart">
      <Suspense fallback={<Skeleton active paragraph={{ rows: 3 }} />}>
        <GenUiBlock code={widget.config.program ?? ""} streaming={false} stateKey={`widget:${widget.id}`} />
      </Suspense>
    </div>
  );
}
