import { Button } from "antd";

import { useReconnect, type Probe } from "./useReconnect";

/**
 * The live half of "the platform is not answering": what is happening right
 * now, and that nothing is asked of the reader. It pings on its own and
 * reloads the moment the API answers; "Check now" is there for the impatient.
 */
export function ReconnectPanel({ onBack, probe }: { onBack: () => void; probe?: Probe }) {
  const { phase, attempts, nextIn, checkNow } = useReconnect(onBack, true, probe);
  const label =
    phase === "back" ? "Back online — reloading…" : phase === "checking" ? "Checking…" : `Next check in ${nextIn}s`;
  return (
    <div className={`nx-reconnect is-${phase}`} role="status" aria-live="polite" data-testid="problem-reconnect">
      <span className="nx-reconnect-dot" aria-hidden="true" />
      <div className="nx-reconnect-text">
        <strong>{phase === "back" ? "Reconnected" : "Reconnecting automatically"}</strong>
        <span>
          {label}
          {attempts > 0 && phase !== "back" ? ` · ${attempts} attempt${attempts === 1 ? "" : "s"}` : ""}
        </span>
      </div>
      <Button size="small" type="text" onClick={checkNow} disabled={phase !== "waiting"} data-testid="problem-check-now">
        Check now
      </Button>
    </div>
  );
}
