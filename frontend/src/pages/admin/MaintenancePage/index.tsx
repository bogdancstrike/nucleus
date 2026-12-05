/**
 * The maintenance page, previewed (§34).
 *
 * What a person sees when the API cannot be reached is a screen nobody on the
 * team sees on purpose — it only appears while something is down, which is
 * the worst moment to discover it reads badly. This draws the real boot-time
 * page, inside a frame, with the outage *simulated*: the reconnect panel pings
 * a pretend API instead of the real one, and "Bring the API back" lets an
 * administrator watch the recovery (the countdown, the attempt count, the
 * reload) without taking anything down. The other problem pages sit beside it
 * for comparison.
 */

import { Button, Card, Segmented, Space, Switch, Typography } from "antd";
import { useCallback, useRef, useState } from "react";

import { usePageCommands } from "@/commands/CommandContext";
import { PageHeader } from "@/components/PageHeader";
import { PROBLEMS, ProblemPage, type ProblemKind } from "@/components/ProblemPage";

import "@/styles/maintenance.css";

const KINDS: { value: ProblemKind; label: string }[] = [
  { value: "maintenance", label: "Maintenance" },
  { value: "server", label: "Server error" },
  { value: "not_found", label: "Not found" },
  { value: "forbidden", label: "No access" },
  { value: "session_expired", label: "Session expired" },
];

const HOW: [string, string][] = [
  ["Counts down a minute", "A visible check every 60 s, with a quiet ping every 5 s underneath — the reader never has to press anything."],
  ["Checks at once", "When the tab is looked at again, or the browser says the network is back."],
  ["Reloads on recovery", "The first answer from the API reloads the page, once; the work in progress is on the server."],
  ["No raw errors", "A proxy's HTML error is reduced to its title, behind “Technical details”."],
];

function SidePanel({ kind, apiUp, setApiUp, restart }: {
  kind: ProblemKind;
  apiUp: boolean;
  setApiUp: (on: boolean) => void;
  restart: () => void;
}) {
  return (
    <Space direction="vertical" size={12} className="nx-mt-side">
      {kind === "maintenance" && (
        <Card size="small" title="Simulate the outage">
          <label className="nx-mt-switch">
            <Switch checked={apiUp} onChange={setApiUp} data-testid="maintenance-api-up" />
            <span>{apiUp ? "The API is answering" : "The API is down"}</span>
          </label>
          <Typography.Paragraph type="secondary" className="nx-mt-note">
            The preview pings a pretend API; the real one is not touched.
          </Typography.Paragraph>
          <Button onClick={restart} data-testid="maintenance-restart">Restart the preview</Button>
        </Card>
      )}
      <Card size="small" title="How it behaves">
        <dl className="nx-mt-how">
          {HOW.map(([term, text]) => (
            <div key={term}><dt>{term}</dt><dd>{text}</dd></div>
          ))}
        </dl>
      </Card>
    </Space>
  );
}

export default function MaintenancePage() {
  const [kind, setKind] = useState<ProblemKind>("maintenance");
  const [apiUp, setApiUp] = useState(false);
  const [run, setRun] = useState(0);
  const [reloaded, setReloaded] = useState(false);
  const up = useRef(apiUp);
  up.current = apiUp;

  const probe = useCallback(async () => {
    await new Promise((resolve) => setTimeout(resolve, 400));
    return up.current;
  }, []);
  const restart = () => {
    setApiUp(false);
    setReloaded(false);
    setRun((n) => n + 1);
  };
  usePageCommands("maintenance-preview", [
    { id: "maintenance.restart", label: "Restart the maintenance preview", keywords: "outage simulate again", run: restart },
    {
      id: "maintenance.api",
      label: apiUp ? "Take the pretend API down" : "Bring the pretend API back",
      keywords: "outage simulate recover reconnect",
      run: () => setApiUp(!apiUp),
    },
  ]);

  return (
    <div className="nu-page nx-mt" data-testid="maintenance-page">
      <PageHeader
        title="Maintenance page"
        subtitle={PROBLEMS[kind].happened}
        actions={
          <Segmented
            value={kind}
            options={KINDS}
            onChange={(next) => {
              setKind(next);
              restart();
            }}
            data-testid="maintenance-kind"
          />
        }
      />
      <div className="nx-mt-layout">
        <div className="nx-mt-frame" data-testid="maintenance-preview">
          <div className="nx-mt-chrome" aria-hidden="true">
            <i /><i /><i />
            <span>{window.location.host}/{kind === "maintenance" ? "" : "…"}</span>
          </div>
          <div className="nx-mt-screen">
            {reloaded ? (
              <div className="nx-mt-reloaded" role="status" data-testid="maintenance-reloaded">
                <strong>The page would reload now.</strong>
                <span>The API answered, so the reader is taken back to where they were.</span>
                <Button onClick={restart}>Run it again</Button>
              </div>
            ) : (
              <ProblemPage
                key={`${kind}-${run}`}
                standalone
                kind={kind}
                probe={probe}
                detail={kind === "maintenance" ? "502 Bad Gateway" : undefined}
                correlationId={kind === "server" ? "3f9c2a7e5b1d4c08a6e2f0b9d7c41e55" : undefined}
                onRetry={() => setReloaded(true)}
              />
            )}
          </div>
        </div>
        <SidePanel kind={kind} apiUp={apiUp} setApiUp={setApiUp} restart={restart} />
      </div>
    </div>
  );
}
