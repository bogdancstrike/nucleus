import { useMutation, useQuery, useQueryClient } from "@tanstack/react-query";
import { App as AntApp, Button, Card, Progress, Skeleton, Space, Tag, Typography } from "antd";
import { Link } from "react-router-dom";

import { onboardingApi, type Checklist as ChecklistData, type OnboardingStep, type SampleArea } from "@/api/onboarding";
import { NxIcon } from "@/components/NxIcon";
import { QueryBoundary } from "@/framework";
import { apiMessageToast } from "@/lib/errors";
import { queryKeys } from "@/lib/queryKeys";
import { relativeTime } from "@/lib/time";

const { Text } = Typography;

type Answer = "done" | "skipped" | "todo";

/** The role's checklist and, for administrators, sample data per area (§38). */
export function useChecklist() {
  const queryClient = useQueryClient();
  const { message } = AntApp.useApp();
  const checklist = useQuery({ queryKey: queryKeys.onboarding(), queryFn: ({ signal }) => onboardingApi.checklist(signal) });
  const accept = (next: ChecklistData) => queryClient.setQueryData<ChecklistData>(queryKeys.onboarding(), next);
  const answer = useMutation({
    mutationFn: ({ key, state }: { key: string; state: Answer }) => onboardingApi.answer(key, state),
    onSuccess: accept,
    onError: apiMessageToast(message, "That could not be saved."),
  });
  const card = useMutation({
    mutationFn: (dismissed: boolean) => onboardingApi.dismiss(dismissed),
    onSuccess: accept,
    onError: apiMessageToast(message, "That could not be saved."),
  });
  return { checklist, answer, card };
}

export function Checklist({ model }: { model: ReturnType<typeof useChecklist> }) {
  const { checklist, answer } = model;
  return (
    <QueryBoundary query={checklist} empty={false} loading={<Skeleton active paragraph={{ rows: 8 }} />} errorTitles={{ failed: "The checklist could not be loaded" }}>
      {(data) => (
        <div className="nx-ob-grid">
          <Card size="small" className="nx-ob-steps" data-testid="onboarding-steps"
            title={<span className="nx-ob-progress-title">
              <Progress percent={data.progress.percent} size="small" strokeColor="var(--nu-accent)" className="nx-ob-bar"
                aria-label={`${data.progress.percent}% done`} />
              <Text type="secondary">{data.progress.done} of {data.progress.total}</Text>
            </span>}>
            <ol className="nx-ob-list">
              {data.steps.map((step, index) => (
                <StepRow key={step.key} step={step} index={index}
                  busy={answer.isPending && answer.variables.key === step.key}
                  onAnswer={(state) => answer.mutate({ key: step.key, state })} />
              ))}
            </ol>
          </Card>
          {data.can_load_samples && <Samples />}
        </div>
      )}
    </QueryBoundary>
  );
}

function Samples() {
  const queryClient = useQueryClient();
  const { message, modal } = AntApp.useApp();
  const samples = useQuery({ queryKey: queryKeys.onboardingSamples(), queryFn: ({ signal }) => onboardingApi.samples(signal) });
  const change = useMutation({
    mutationFn: async ({ area, load }: { area: string; load: boolean }): Promise<{ areas: SampleArea[]; created?: number }> =>
      load ? onboardingApi.load(area) : onboardingApi.remove(area),
    onSuccess: (answer, { load }) => {
      queryClient.setQueryData(queryKeys.onboardingSamples(), { areas: answer.areas });
      void queryClient.invalidateQueries({ predicate: (query) => query.queryKey[0] !== queryKeys.onboardingSamples()[0] });
      void message.success(load ? `Loaded ${answer.created ?? 0} sample records` : "Sample data removed");
    },
    onError: apiMessageToast(message, "That could not be done."),
  });
  const busy = (area: string) => change.isPending && change.variables.area === area;
  return (
    <Card size="small" title="Sample data" className="nx-ob-samples" data-testid="sample-data">
      <Text type="secondary" className="nx-ob-hint">
        Explore an empty module with a small realistic dataset. Everything loaded is tagged; removing it deletes exactly those records.
      </Text>
      <QueryBoundary query={samples} empty={false} loading={<Skeleton active paragraph={{ rows: 4 }} />}>
        {(data) => (
          <ul className="nx-ob-areas">
            {data.areas.map((area) => (
              <li key={area.key} data-testid={`sample-${area.key}`}>
                <span className="nx-ob-area-name"><Link to={area.route}>{area.label}</Link>
                  {area.loaded > 0 && <Tag bordered={false} color="blue">{area.loaded} sample</Tag>}</span>
                {area.loaded > 0 ? (
                  <Button danger loading={busy(area.key)} disabled={change.isPending} data-testid={`remove-sample-${area.key}`}
                    onClick={() => modal.confirm({
                      title: `Remove the sample ${area.label.toLowerCase()}?`,
                      content: `The ${area.loaded} records the sample created are deleted. Nothing else is touched.`,
                      okText: "Remove", okButtonProps: { danger: true },
                      onOk: () => change.mutateAsync({ area: area.key, load: false }),
                    })}>
                    Remove
                  </Button>
                ) : (
                  <Button loading={busy(area.key)} disabled={change.isPending} data-testid={`load-sample-${area.key}`}
                    onClick={() => change.mutate({ area: area.key, load: true })}>
                    Load
                  </Button>
                )}
              </li>
            ))}
          </ul>
        )}
      </QueryBoundary>
    </Card>
  );
}

function StepRow({ step, index, busy, onAnswer }: { step: OnboardingStep; index: number; busy: boolean; onAnswer: (state: Answer) => void }) {
  return (
    <li className={`nx-ob-step nx-ob-step--${step.state}`} data-testid={`step-${step.key}`}>
      <span className="nx-ob-step-mark" aria-hidden="true">{step.state === "done" ? <NxIcon name="check" size={14} /> : index + 1}</span>
      <span className="nx-ob-step-text">
        <strong>{step.title}</strong>
        <span>{step.description}</span>
        <small>
          {step.state === "done" && step.auto ? "Done — we noticed" : step.state === "done" ? `Marked done${step.completed_at ? ` ${relativeTime(step.completed_at)}` : ""}`
            : step.state === "skipped" ? "Skipped" : step.automatic ? "Ticks itself off when you do it" : ""}
        </small>
      </span>
      <Space size={6} wrap className="nx-ob-step-actions">
        <Link to={step.to}><Button type={step.state === "todo" ? "primary" : "default"}>{step.action}</Button></Link>
        {step.state === "todo" ? (
          <>
            <Button onClick={() => onAnswer("done")} loading={busy} data-testid={`done-${step.key}`}>Mark done</Button>
            <Button type="text" onClick={() => onAnswer("skipped")} disabled={busy} data-testid={`skip-${step.key}`}>Skip</Button>
          </>
        ) : !step.auto && (
          <Button type="text" onClick={() => onAnswer("todo")} loading={busy} data-testid={`undo-${step.key}`}>Undo</Button>
        )}
      </Space>
    </li>
  );
}
