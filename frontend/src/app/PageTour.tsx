/**
 * The Help button, doing something (§77).
 *
 * It rendered a circle that answered no press — which is worse than no button
 * at all, because a control that does nothing teaches somebody that the chrome
 * of this product is decorative and they stop trying the rest of it.
 *
 * Pressing it now explains *the page they are on*, pointing at the real
 * controls with AntD's `Tour`. Three decisions worth stating.
 *
 * **Targets are resolved when the tour starts, not when the shell renders.**
 * Half of these pages differ by role, and the rest draw their controls once
 * their data arrives, so the runner waits briefly for each target and drops
 * the ones that never appear. A tour with nothing left to point at is not
 * offered — an opening paragraph alone is not a tour of the page.
 *
 * **The spotlight is drawn in screen pixels.** The page is zoomed by the
 * density and text-size preferences; the tour's layer cancels that zoom, so
 * the hole AntD cuts from `getBoundingClientRect` sits on the control.
 *
 * **A page with nothing declared says so.** The button stays, disabled, with a
 * tooltip naming the page — rather than vanishing, which would leave somebody
 * wondering whether help exists at all.
 *
 * **It never opens itself.** A tour that runs on first visit is a modal
 * somebody dismisses without reading; this one is asked for.
 */

import { App, Button, Popover, Tooltip, Tour, type TourProps } from "antd";
import { QuestionCircleOutlined } from "@ant-design/icons";
import { useCallback, useEffect, useState } from "react";
import { NxIcon } from "@/components/NxIcon";
import { useLocation, useSearchParams } from "react-router-dom";

import { useAuth } from "@/auth/AuthProvider";
import { FEATURES, useFeature } from "@/settings/features";
import { PageAsk } from "@/components/assistant/PageAsk";

import { availableStops, pointsAtSomething, resolveStops, targetOf } from "./tour/resolveStops";
import { tourFor, type TourStop } from "./tours";
import { useFollowTarget } from "./tour/useFollowTarget";

/** Asks the button-less runner (the phone's) to start this page's tour. */
export const TAKE_TOUR_EVENT = "nu:take-tour";

export function requestTour() {
  window.dispatchEvent(new Event(TAKE_TOUR_EVENT));
}

/** The popover's footprint, generously: AntD draws it 520 wide and about 190 tall. */
const PANEL = { width: 532, height: 240 };
const GAP = 6;

/**
 * Where a stop's panel goes, chosen from the target's size.
 *
 * The target is scrolled to the middle of its scroller, so the room above and
 * below it is what is left of the window, halved. Below if that fits the
 * panel, beside it if the width allows, and otherwise — a board or a table
 * that fills the screen — pinned to the window's corner over the target,
 * since there is nowhere beside it to go and a panel hanging off the bottom
 * of the screen cannot be read. A pinned stop scrolls its target to the top
 * rather than the middle, so the panel at the bottom covers as little of it as
 * the screen allows.
 */
export function placementFor(
  box: { left: number; right: number; width: number; height: number },
  viewport: { width: number; height: number },
): Pick<NonNullable<TourProps["steps"]>[number], "placement" | "className" | "arrow" | "scrollIntoViewOptions"> {
  const panelWidth = Math.min(PANEL.width, viewport.width - 24);
  if ((viewport.height - box.height) / 2 - GAP >= PANEL.height) return { placement: "bottom" };
  if (viewport.width - box.right - GAP >= panelWidth) return { placement: "right" };
  if (box.left - GAP >= panelWidth) return { placement: "left" };
  return { placement: "bottom", className: "nu-tour-pinned", arrow: false, scrollIntoViewOptions: { block: "start", inline: "nearest" } };
}

/** The steps AntD draws, each target re-read when its step is shown. */
function toSteps(stops: TourStop[]): TourProps["steps"] {
  const viewport = { width: window.innerWidth, height: window.innerHeight };
  return stops.map((stop) => {
    const element = targetOf(stop);
    return {
      title: stop.title,
      description: stop.description,
      ...(stop.target ? { target: () => targetOf(stop) as HTMLElement } : {}),
      ...(element ? placementFor(element.getBoundingClientRect(), viewport) : {}),
    };
  });
}

export function PageTour({ variant = "circle" }: { variant?: "circle" | "side" | "rail" | "none" } = {}) {
  const location = useLocation();
  const { message } = App.useApp();
  const [open, setOpen] = useState(false);
  const [step, setStep] = useState(0);
  useFollowTarget(open, step);
  const [shown, setShown] = useState<TourStop[]>([]);
  // The help panel (§46): the tour, and a question about this page. Without
  // the assistant the button opens the tour directly, as it always did.
  const [panel, setPanel] = useState(false);
  // The question half is the AI page-help feature (§27); the tour is not.
  const pageHelpOn = useFeature(FEATURES.aiPageHelp);
  const canAsk = useAuth().can("ai.use") && pageHelpOn;
  const stops = tourFor(location.pathname);

  /**
   * Resolve the targets *now*, waiting briefly for any the page has not drawn
   * yet, then open. A tour with nothing on screen to point at is not offered.
   */
  const start = useCallback(async () => {
    if (!stops) return;
    const ready = await resolveStops(stops);
    if (!pointsAtSomething(ready)) {
      void message.info("Nothing on this page to point at right now.");
      return;
    }
    setShown(ready);
    setStep(0);
    setOpen(true);
  }, [stops, message]);

  // A page change ends a tour pointing at the page that has gone.
  useEffect(() => setOpen(false), [location.pathname]);

  // Every variant answers a request: the shell draws exactly one per device
  // (the sidebar's, the tablet rail's, the phone's button-less one).
  useEffect(() => {
    const listener = () => void start();
    window.addEventListener(TAKE_TOUR_EVENT, listener);
    return () => window.removeEventListener(TAKE_TOUR_EVENT, listener);
  }, [start]);

  // `?tour=1` — a link that opens a page *and* its tour (the getting-started
  // guide's "Take the tour"). The parameter is taken out first, so a reload
  // or Back does not start it again.
  const [params, setParams] = useSearchParams();
  const asked = params.get("tour") === "1";
  useEffect(() => {
    if (!asked) return;
    setParams((current) => {
      const next = new URLSearchParams(current);
      next.delete("tour");
      return next;
    }, { replace: true });
    void start();
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [asked]);

  const tour = (
    <Tour
      open={open}
      onClose={() => setOpen(false)}
      onChange={setStep}
      steps={toSteps(shown)}
      rootClassName="nx-ov-tour"
      // The middle of the scroller it lives in, so the popover has room on
      // one side or the other.
      scrollIntoViewOptions={{ block: "center", inline: "nearest" }}
      // Every step says what it is for rather than counting down, so the
      // last one closes rather than promising more.
      indicatorsRender={(current, total) => (
        <span className="nu-tour-count">
          {current + 1} of {total}
        </span>
      )}
    />
  );

  if (variant === "none") return tour;

  // Read when the panel renders — that is, when somebody opened it — so the
  // count is what is on screen, not what was there when the shell first drew.
  const offered = Boolean(stops && pointsAtSomething(stops));
  const count = stops ? availableStops(stops).length : 0;

  return (
    <>
      <Popover
        open={canAsk && panel}
        onOpenChange={(next) => setPanel(canAsk && next)}
        trigger="click"
        placement="bottomRight"
        overlayClassName="nx-ai-helppanel"
        content={
          <div className="nx-ai-helppanel-body" data-testid="help-panel">
            <Button
              block
              disabled={!offered}
              onClick={() => {
                setPanel(false);
                void start();
              }}
              data-testid="help-take-tour"
            >
              {offered ? `Take the tour · ${count} stops` : "No tour for this page yet"}
            </Button>
            <PageAsk stops={stops} onDone={() => setPanel(false)} />
          </div>
        }
      >
        <Tooltip
          title={
            stops
              ? "A quick tour of this page"
              : canAsk
                ? "Ask about this page"
                : `There is no tour for ${location.pathname} yet`
          }
        >
          {/* Disabled rather than hidden: a button that disappears on some pages
              leaves somebody wondering whether help exists at all (§76). */}
          {variant === "circle" ? (
            <Button
              shape="circle"
              aria-label="Help"
              data-testid="page-tour"
              disabled={!canAsk && !stops}
              icon={<QuestionCircleOutlined />}
              onClick={canAsk ? undefined : () => void start()}
            />
          ) : (
            <button
              type="button"
              className={`nx-help nx-help--${variant}`}
              aria-label="Help"
              data-testid="page-tour"
              disabled={!canAsk && !stops}
              onClick={canAsk ? undefined : () => void start()}
            >
              <NxIcon name="help" />
              <span className="nx-fold-label">Help &amp; page tour</span>
            </button>
          )}
        </Tooltip>
      </Popover>
      {tour}
    </>
  );
}
