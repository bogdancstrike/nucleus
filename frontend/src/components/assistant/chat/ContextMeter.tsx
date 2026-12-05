/**
 * How full this conversation's context is — what is sent to the model each
 * turn, against the reader's budget — and a way to compact it now. Autocompact
 * does the same on its own past three quarters of the budget, when it is on.
 */
import { useMutation, useQueryClient } from "@tanstack/react-query";
import { Button, Popover, Progress } from "antd";

import { contextUsed, harnessApi, type ContextUse } from "@/api/assistantHarness";
import { queryKeys } from "@/lib/queryKeys";

const short = (n: number) => (n >= 1000 ? `${(n / 1000).toFixed(n >= 10_000 ? 0 : 1)}k` : String(n));

export function ContextMeter({ conversationId, context, disabled }: { conversationId: string; context: ContextUse; disabled?: boolean }) {
  const queryClient = useQueryClient();
  const used = contextUsed(context);
  const percent = Math.min(100, Math.round((used / Math.max(1, context.budget)) * 100));
  const compact = useMutation({
    mutationFn: () => harnessApi.compact(conversationId),
    onSuccess: () => queryClient.invalidateQueries({ queryKey: queryKeys.assistantConversation(conversationId) }),
  });
  const detail = (
    <div className="nx-ai-ctx-detail" data-testid="assistant-context-detail">
      <p>
        About <b>{used.toLocaleString()}</b> of {context.budget.toLocaleString()} tokens go to the model each turn
        {context.system !== undefined && context.messages !== undefined
          ? ` — ${context.system.toLocaleString()} for instructions and components, ${context.messages.toLocaleString()} for the conversation`
          : ""}.
      </p>
      <p className="nx-ai-muted">
        {context.compacted ? "Older messages are already summarised. " : ""}
        Compacting summarises older messages into one, keeping the last few as they are.
      </p>
      <Button size="small" loading={compact.isPending} disabled={disabled} onClick={() => compact.mutate()} data-testid="assistant-compact">
        Compact now
      </Button>
    </div>
  );
  return (
    <Popover content={detail} title="Context" trigger="click" placement="bottomRight">
      <button type="button" className="nx-ai-ctx" aria-label={`Context ${percent}% full — details`} data-testid="assistant-context">
        <Progress aria-hidden type="circle" percent={percent} size={18} showInfo={false}
          status={percent > 90 ? "exception" : "normal"} strokeWidth={14} />
        <span>{short(used)} / {short(context.budget)}</span>
      </button>
    </Popover>
  );
}
