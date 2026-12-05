/**
 * AI briefing: what the other widgets on this dashboard show, said in a few
 * lines. Waits for them to finish drawing, then sends their numbers (from the
 * cache, see `facts.ts`); the server caches the answer per person and facts.
 */
import { ReloadOutlined } from "@ant-design/icons";
import { useIsFetching, useMutation, useQuery, useQueryClient } from "@tanstack/react-query";
import { Button, Skeleton, Tooltip } from "antd";
import { useMemo } from "react";

import { aiWidgetsApi } from "@/api/aiWidgets";
import type { DashboardWidget } from "@/api/dashboards";
import { Markdown } from "@/components/assistant/Markdown";
import { EmptyState } from "@/components/EmptyState";
import { queryKeys } from "@/lib/queryKeys";
import "@/styles/genui.css";

import { WidgetError } from "../WidgetError";
import { widgetFacts } from "./facts";

export function BriefBody({ widget, siblings, title }: { widget: DashboardWidget; siblings: DashboardWidget[]; title: string }) {
  const client = useQueryClient();
  // Still drawing: the briefing would read half a dashboard.
  const drawing = useIsFetching({ predicate: (query) => query.queryKey[0] === "analysis" || query.queryKey[0] === "entity-insights" });
  const facts = useMemo(() => (drawing ? [] : widgetFacts(client, siblings)), [client, siblings, drawing]);
  const focus = widget.config.focus;
  const key = queryKeys.assistantWidgetBrief(widget.id, JSON.stringify(facts), focus ?? "");
  const brief = useQuery({
    queryKey: key,
    queryFn: ({ signal }) => aiWidgetsApi.brief({ title, facts, focus }, signal),
    enabled: facts.length > 0,
    staleTime: 30 * 60_000,
    retry: false,
  });
  const refresh = useMutation({
    mutationFn: () => aiWidgetsApi.brief({ title, facts, focus, refresh: true }),
    onSuccess: (data) => client.setQueryData(key, data),
  });

  if (!drawing && facts.length === 0) {
    return <EmptyState compact title="Nothing to read yet — add charts or numbers to this dashboard and the briefing will say what they show." />;
  }
  if (drawing || brief.isLoading) return <Skeleton active title={false} paragraph={{ rows: 4 }} />;
  if (brief.isError) return <WidgetError error={brief.error} entity="" />;
  const data = refresh.data ?? brief.data;
  return (
    <div className="nx-genui-wbrief" data-testid="ai-brief">
      <Markdown text={data?.text ?? ""} />
      <div className="nx-genui-wfoot">
        <span>
          {data?.source === "ai" ? "Written by the assistant" : "Summarised without the assistant"} from {data?.widgets} widget
          {data?.widgets === 1 ? "" : "s"}
        </span>
        <Tooltip title="Write it again">
          <Button type="text" aria-label="Write the briefing again" icon={<ReloadOutlined />}
            loading={refresh.isPending} onClick={() => refresh.mutate()} />
        </Tooltip>
      </div>
    </div>
  );
}
