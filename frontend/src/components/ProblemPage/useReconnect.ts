/**
 * Waiting for the platform to come back, so the reader does not have to.
 *
 * Two clocks. The one the reader sees counts down a full minute to the next
 * check, then checks, then starts again — a calm, legible rhythm rather than
 * a number flickering every few seconds. Underneath, a quiet ping every five
 * seconds means the page does not wait out the minute: the first answer from
 * the API reloads it. Looking at the tab again, or the browser coming back
 * online, checks at once — the moments a reader would press "Try again".
 * `/meta/app` is the ping: unauthenticated, tiny, and the first call the app
 * makes at boot, so if it answers the boot will get past where it failed.
 */
import { useCallback, useEffect, useRef, useState } from "react";

import { API_PREFIX } from "@/config";

export const PING_PATH = "/meta/app";
/** The visible countdown between checks. */
export const CYCLE_MS = 60_000;
/** The quiet background ping. */
export const QUIET_MS = 5_000;

export type ReconnectState = { phase: "waiting" | "checking" | "back"; attempts: number; nextIn: number };

/** Whether the API answers. Injectable, so the admin preview can simulate an outage. */
export type Probe = (signal: AbortSignal) => Promise<boolean>;

/** A ping that has not answered by then is a failure: a hung proxy must not stop the checks for good. */
export const PING_TIMEOUT_MS = 8_000;

async function ping(signal: AbortSignal): Promise<boolean> {
  const timeout = new AbortController();
  const stop = () => timeout.abort();
  const timer = window.setTimeout(stop, PING_TIMEOUT_MS);
  signal.addEventListener("abort", stop);
  try {
    const response = await fetch(`${API_PREFIX}${PING_PATH}`, { signal: timeout.signal, cache: "no-store", credentials: "omit" });
    return response.ok;
  } catch {
    return false;
  } finally {
    window.clearTimeout(timer);
    signal.removeEventListener("abort", stop);
  }
}

export function useReconnect(
  onBack: () => void,
  enabled = true,
  probe: Probe = ping,
): ReconnectState & { checkNow: () => void } {
  const [state, setState] = useState<ReconnectState>({ phase: "waiting", attempts: 0, nextIn: CYCLE_MS / 1000 });
  const due = useRef(Date.now() + CYCLE_MS);
  const quietDue = useRef(Date.now() + QUIET_MS);
  const busy = useRef(false);
  /** Set once the API answers: one reload is enough, and later pings would ask for more. */
  const done = useRef(false);
  const back = useRef(onBack);
  back.current = onBack;
  const probeRef = useRef(probe);
  probeRef.current = probe;

  /** One ping; `visible` checks count as attempts and restart the minute. */
  const check = useCallback(async (signal: AbortSignal, visible: boolean) => {
    if (busy.current || done.current) return;
    busy.current = true;
    if (visible) setState((s) => ({ ...s, phase: "checking" }));
    const ok = await probeRef.current(signal);
    busy.current = false;
    if (signal.aborted) return;
    quietDue.current = Date.now() + QUIET_MS;
    if (ok) {
      done.current = true;
      setState((s) => ({ ...s, phase: "back", attempts: s.attempts + (visible ? 1 : 0), nextIn: 0 }));
      back.current();
      return;
    }
    if (visible) {
      due.current = Date.now() + CYCLE_MS;
      setState((s) => ({ phase: "waiting", attempts: s.attempts + 1, nextIn: CYCLE_MS / 1000 }));
    }
  }, []);

  const controller = useRef<AbortController | null>(null);
  const checkNow = useCallback(() => {
    if (controller.current) void check(controller.current.signal, true);
  }, [check]);

  useEffect(() => {
    if (!enabled) return;
    const abort = new AbortController();
    controller.current = abort;
    due.current = Date.now() + CYCLE_MS;
    quietDue.current = Date.now() + QUIET_MS;
    const tick = window.setInterval(() => {
      if (busy.current || done.current) return;
      const now = Date.now();
      if (due.current - now <= 0) void check(abort.signal, true);
      else if (quietDue.current - now <= 0) void check(abort.signal, false);
      const left = Math.max(0, Math.ceil((due.current - now) / 1000));
      setState((s) => (s.phase === "waiting" && s.nextIn !== left ? { ...s, nextIn: left } : s));
    }, 250);
    const soon = () => void check(abort.signal, true);
    const visible = () => document.visibilityState === "visible" && soon();
    window.addEventListener("online", soon);
    document.addEventListener("visibilitychange", visible);
    return () => {
      abort.abort();
      window.clearInterval(tick);
      window.removeEventListener("online", soon);
      document.removeEventListener("visibilitychange", visible);
    };
  }, [enabled, check]);

  return { ...state, checkNow };
}
