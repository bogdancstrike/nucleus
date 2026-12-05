/** The AI kinds (§41): the assistant on the grid. Offered with `ai.use` only (the server decides). */

import { BulbOutlined, MessageOutlined, RobotOutlined } from "@ant-design/icons";

import type { WidgetKind } from "@/api/dashboards";
import { SERIES } from "@/theme/tokens";

import type { KindSpec } from "./spec";

export const AI_KINDS = {
  AI_BRIEF: {
    label: "AI briefing",
    question: "What do the other widgets on this dashboard say, in a few lines?",
    icon: <BulbOutlined />,
    colour: SERIES[5],
    family: "ai",
    maximum: 2,
    needs: "nothing",
    page: "/assistant",
  },
  AI_CHART: {
    label: "AI chart",
    question: "Describe a chart, numbers or a table — the assistant builds it once, and it stays live.",
    icon: <RobotOutlined />,
    colour: SERIES[2],
    family: "ai",
    maximum: 8,
    needs: "nothing",
    page: "/assistant",
  },
  AI_ASK: {
    label: "Ask the assistant",
    question: "A question box on the dashboard, answered in place from your records.",
    icon: <MessageOutlined />,
    colour: SERIES[6],
    family: "ai",
    maximum: 2,
    needs: "nothing",
    page: "/assistant",
  },
} satisfies Partial<Record<WidgetKind, KindSpec>>;
