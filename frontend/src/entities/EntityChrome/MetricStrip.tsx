import { Card, Skeleton } from "antd";

import { StatCard } from "@/components/StatCard";
import type { EntityView } from "@/entities/useEntityView";

import { formatMetric } from "./formatMetric";

/**
 * The dataset's declared headline numbers, over the rows currently in view.
 *
 * A tile with a `filter` is a control: clicking it narrows the list to the
 * rows it counted (§44). One without is a total, and totals are not filters.
 */
export function MetricStrip({
  view,
  accents = [],
}: {
  view: EntityView;
  /** Per-tile accent, in declaration order. */
  accents?: string[];
}) {
  const metrics = view.insights.data?.metrics ?? [];
  if (view.insights.isLoading) {
    // The strip's place while the numbers are counted: arriving from nothing,
    // it pushed the filters and the board down by a row of cards.
    return <MetricStripPlaceholder count={Math.max(accents.length, 4)} testId="entity-metrics-loading" />;
  }
  if (metrics.length === 0) return null;

  return (
    <div className="nu-metric-strip" data-testid="entity-metrics">
      {metrics.map((metric, index) => {
        const shown = formatMetric(metric);
        const field = Object.keys(metric.filter)[0];
        const values = field ? metric.filter[field] : undefined;
        const applies = Boolean(field && values && values.length === 1);
        return (
          <StatCard
            key={metric.key}
            label={metric.label}
            value={0}
            displayValue={shown.value}
            unit={shown.unit}
            accent={accents[index] ?? "accent"}
            hint={metric.hint}
            onClick={
              applies
                ? () => view.setFilter(field!, values![0] ?? null)
                : undefined
            }
          />
        );
      })}
    </div>
  );
}

/**
 * A strip of tiles held while their numbers are counted, each as tall as a
 * real one — a strip arriving from nothing pushes everything under it down.
 */
export function MetricStripPlaceholder({ count, testId }: { count: number; testId?: string }) {
  return (
    <div className="nu-metric-strip" aria-hidden data-testid={testId}>
      {Array.from({ length: count }).map((_, index) => (
        <Card key={index} className="nu-statcard nu-statcard--placeholder">
          <Skeleton active title={{ width: "45%" }} paragraph={{ rows: 1, width: "30%" }} />
        </Card>
      ))}
    </div>
  );
}
