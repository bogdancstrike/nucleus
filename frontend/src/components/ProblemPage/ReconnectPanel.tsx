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
    phase === "back"
      ? "Back online — reloading…"
      : phase === "checking"
        ? "Checking…"
        : `Next check in ${Math.floor(nextIn / 60)}:${String(nextIn % 60).padStart(2, "0")} — sooner if it answers`;
  const seconds = phase === "waiting" ? nextIn : 0;
  return (
    <div className={`nx-reconnect is-${phase}`} role="status" aria-live="polite" data-testid="problem-reconnect">
      <div className="nx-reconnect-clock" aria-hidden="true">
        <span className="nx-reconnect-unit"><b>{String(Math.floor(seconds / 60)).padStart(2, "0")}</b><small>min</small></span>
        <span className="nx-reconnect-sep">:</span>
        <span className="nx-reconnect-unit"><b>{String(seconds % 60).padStart(2, "0")}</b><small>sec</small></span>
        <span className="nx-reconnect-gap" />
        <span className="nx-reconnect-unit"><b>{attempts}</b><small>{attempts === 1 ? "attempt" : "attempts"}</small></span>
      </div>
      <div className="nx-reconnect-line">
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
    </div>
  );
}
