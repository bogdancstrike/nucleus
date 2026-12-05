import type { ReactNode } from "react";

/**
 * One surface for every way the platform can fail to show a page (§34).
 *
 * There were three before this, each written where somebody happened to need
 * it: a bare `404` in the router, a `403` in the shell, and "Could not sign you
 * in" at boot. Three tones, three shapes, and none of them carrying the
 * correlation id — so the one thing a reader can hand to somebody who could
 * actually help was the one thing missing. A fourth was absent entirely: a
 * component that threw took the whole application down to a white page.
 *
 * The declaration is the point. Each kind says **what happened** and **what to
 * do next**, in that order, because a page that only names the status code has
 * told the reader nothing they can act on; and whether a retry could plausibly
 * help, which is what decides the primary button. A wrong address does not get
 * a "Try again" that will fail identically, and a server fault does not get a
 * link to the noticeboard.
 *
 * Deliberately not an `EmptyState`: an empty list is a normal answer to a
 * reasonable question, and dressing a failure as one teaches a reader to
 * ignore both.
 */

import { ProblemActions } from "./ProblemActions";
import { ReconnectPanel } from "./ReconnectPanel";
import type { Probe } from "./useReconnect";
import { NxLogo } from "@/components/NxIcon";

import { ProblemArt } from "./ProblemArt";
import { EYEBROW, EYEBROW_CODE, Reference, STATUS_LINE, TONE, emphasiseLast } from "./parts";
import { ERROR_SLUGS, PROBLEMS, type ProblemKind } from "./problems";

export { ERROR_SLUGS, PROBLEMS, PROBLEM_KINDS, problemFor, type ProblemKind } from "./problems";

export function ProblemPage({
  kind,
  correlationId,
  missing = [],
  detail,
  onRetry,
  onSignIn,
  standalone = false,
  probe,
}: {
  kind: ProblemKind;
  /** From the failed request, when there was one. */
  correlationId?: string;
  /** The permissions the server named, for `forbidden`. */
  missing?: string[];
  /** Anything the caller knows that the declaration cannot. */
  detail?: ReactNode;
  /** Supplied when the caller can actually retry; the button is hidden otherwise. */
  onRetry?: () => void;
  /**
   * What "Sign in again" does.
   *
   * Supplied by the route, because the correct action is not a reload: a
   * revoked session is keyed on the identity provider's session id, and a
   * browser holding the SSO cookie reloads straight back into the same one.
   * See `keycloak.signInAgain`.
   */
  onSignIn?: () => void;
  /** Outside the shell — at boot, before there is a sidebar to sit next to. */
  standalone?: boolean;
  /** How the reconnect panel asks whether the API is back; the admin preview simulates one. */
  probe?: Probe;
}) {
  const problem = PROBLEMS[kind];
  const body = (
    <div className={`nx-pp${standalone ? " is-standalone" : ""}`} data-testid={`problem-${kind}`}>
      {standalone && (
        <header className="nx-pp-bar">
          <span className="nx-pp-brand"><NxLogo size={26} /> Nucleus</span>
          <span className={`nx-pp-status is-${TONE[kind]}`}>
            <i aria-hidden="true" /> {STATUS_LINE[kind]}
          </span>
        </header>
      )}
      <section className="nx-pp-main" aria-labelledby="nx-pp-title">
        <div className="nx-pp-copy">
          <span className={`nx-pp-eyebrow is-${TONE[kind]}`}>
            <b>{EYEBROW_CODE[kind]}</b> {EYEBROW[kind]}
          </span>
          <h1 id="nx-pp-title" className="nx-pp-title">{emphasiseLast(problem.title)}</h1>
          <div className="nx-pp-text">
            <p className="nx-pp-lede">{problem.happened}</p>
            <p>{problem.next}</p>
            {missing.length > 0 && (
              // The same sentence every disabled control in the product uses,
              // word for word. A refusal phrased one way in a tooltip and
              // another on a page reads as two different rules.
              <p data-testid="problem-missing">
                Your role does not include {missing.join(" and ")}.
              </p>
            )}
          </div>
          {/* Waiting for the API is the boot screen's job, not the gallery's:
              in the shell the API is plainly up, and a ping would reload. */}
          {standalone && kind === "maintenance" && onRetry && <ReconnectPanel onBack={onRetry} probe={probe} />}
          <ProblemActions kind={kind} missing={missing} standalone={standalone} onRetry={onRetry} onSignIn={onSignIn} />
          {detail && (
            <details className="nx-pp-details" data-testid="problem-detail">
              <summary>Technical details</summary>
              <div className="nu-problem-detail">{detail}</div>
            </details>
          )}
          {correlationId ? (
            <Reference correlationId={correlationId} />
          ) : (
            <span className="nx-pp-where">
              {typeof window !== "undefined" ? window.location.pathname : ""} · {ERROR_SLUGS[kind]}
            </span>
          )}
        </div>
        <div className="nx-pp-art">
          <ProblemArt kind={kind} />
        </div>
      </section>
    </div>
  );

  return standalone ? <div className="nu-boot nu-boot--problem">{body}</div> : body;
}
