/**
 * What an AI widget is told. The AI chart is composed here, once: the
 * description goes to the assistant, the program it writes is previewed live
 * and kept in a hidden field, and saving stores it on the widget.
 */
import { RobotOutlined } from "@ant-design/icons";
import { useMutation } from "@tanstack/react-query";
import { Alert, Button, Form, Input, Skeleton } from "antd";
import { Suspense, lazy } from "react";

import { aiWidgetsApi } from "@/api/aiWidgets";
import type { WidgetKind } from "@/api/dashboards";
import { ApiError } from "@/api/client";

const GenUiBlock = lazy(() => import("@/components/genui/GenUiBlock"));

function ChartFields() {
  const form = Form.useFormInstance();
  const program = Form.useWatch<string | undefined>("program", form);
  const compose = useMutation({
    mutationFn: (prompt: string) => aiWidgetsApi.program({ prompt }),
    onSuccess: (data) => form.setFieldsValue({ program: data.program }),
  });
  return (
    <>
      <Form.Item name="prompt" label="Describe it" rules={[{ required: true, message: "Say what the chart should show" }]}
        extra="e.g. “Revenue by month this year, with total revenue and average order as numbers above it”.">
        <Input.TextArea autoSize={{ minRows: 2, maxRows: 5 }} maxLength={500} />
      </Form.Item>
      <Form.Item name="program" hidden><Input /></Form.Item>
      <Button icon={<RobotOutlined />} loading={compose.isPending}
        onClick={() => void form.validateFields(["prompt"]).then(({ prompt }: { prompt: string }) => compose.mutate(prompt), () => undefined)}>
        {program ? "Compose again" : "Compose with the assistant"}
      </Button>
      {compose.isError && (
        <Alert type="error" showIcon className="nx-genui-wcompose-error"
          message={compose.error instanceof ApiError ? compose.error.message : "The assistant could not compose that."} />
      )}
      {program && (
        <div className="nx-genui-wpreview" data-testid="ai-chart-preview">
          <Suspense fallback={<Skeleton active paragraph={{ rows: 3 }} />}>
            <GenUiBlock code={program} streaming={false} />
          </Suspense>
        </div>
      )}
    </>
  );
}

function BriefFields() {
  return (
    <Form.Item name="focus" label="What matters most" extra="Optional — the briefing leans on it, e.g. “late orders and the biggest customers”.">
      <Input maxLength={300} />
    </Form.Item>
  );
}

function AskFields() {
  return (
    <Form.Item name="prompt" label="A question to start with" extra="Optional — filled in for whoever opens the dashboard.">
      <Input maxLength={300} placeholder="Which customers ordered the most this quarter?" />
    </Form.Item>
  );
}

export const AI_FIELDS: Partial<Record<WidgetKind, () => JSX.Element>> = {
  AI_BRIEF: BriefFields,
  AI_CHART: ChartFields,
  AI_ASK: AskFields,
};
