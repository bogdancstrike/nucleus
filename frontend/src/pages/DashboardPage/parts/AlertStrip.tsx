import { Card, Skeleton, Space, Tag, Typography } from "antd";
import { AlertOutlined } from "@ant-design/icons";

import { withOrigin } from "@/entities/drilldown";

import { SEVERITY } from "../model";
const { Text } = Typography;

import type { DashboardPageData } from "../useDashboardPage";

/** Only what is actually wrong, each one clickable (§66). */
/**
 * The strip's shape while the summary loads: the heading and four pills about
 * as wide as real alerts, so it wraps the way the real strip will at every
 * width. Arriving from nothing, the strip pushed the KPIs and charts down by
 * its whole height once the data came (195px on a phone).
 */
const PLACEHOLDER_PILLS = [286, 259, 227, 243];

export function AlertStrip({ page }: { page: DashboardPageData }) {
  const { navigate, here, data, isLoading } = page;
  return (
    <>
      {isLoading && (
        <Card size="small" className="nu-alert-strip" aria-hidden style={{ marginBottom: 16 }}>
          <Space size={6} wrap>
            <AlertOutlined style={{ color: "var(--nu-text-tertiary)" }} />
            <Text strong style={{ marginRight: 4 }} type="secondary">
              Needs attention
            </Text>
            {PLACEHOLDER_PILLS.map((width, index) => (
              <Skeleton.Button key={index} active size="small" style={{ width, maxWidth: "100%", height: 30 }} />
            ))}
          </Space>
        </Card>
      )}
      {/* ── alerts (§66): only what is actually wrong, each one clickable ── */}
      {data && data.alerts.length > 0 && (
        <Card
          size="small"
          className="nu-alert-strip"
          data-testid="dashboard-alerts"
          style={{ marginBottom: 16 }}
        >
          <Space size={6} wrap>
            <AlertOutlined style={{ color: "var(--nu-warning-ink)" }} />
            <Text strong style={{ marginRight: 4 }}>
              Needs attention
            </Text>
            {data.alerts.map((alert) => (
              <Tag
                key={alert.key}
                color={SEVERITY[alert.severity]}
                className="nu-alert-tag"
                onClick={() => navigate(withOrigin(alert.link, here()))}
                role="button"
                tabIndex={0}
                onKeyDown={(event) => {
                  if (event.key === "Enter" || event.key === " ") {
                    event.preventDefault();
                    navigate(withOrigin(alert.link, here()));
                  }
                }}
              >
                {alert.message}
              </Tag>
            ))}
          </Space>
        </Card>
      )}
    </>
  );
}
