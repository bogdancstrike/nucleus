/**
 * Waiting for the platform to come back, so the reader does not have to.
 *
 * The API is pinged on a backoff — 2 s, then 4, 8, capped at 15 — and at once
 * whenever the browser says it is back online or the tab is looked at again,
 * because those are the moments a reader would otherwise press "Try again".
 * `/meta/app` is the ping: unauthenticated, tiny, and the first call the app
 * makes at boot, so if it answers the boot will get past where it failed.
 * When it answers, `onBack` runs (the boot screen reloads the page).
 */
import { useCallback, useEffect, useRef, useState } from "react";

import { API_PREFIX } from "@/config";

export const PING_PATH = "/meta/app";
const FIRST = 2_000;
const CAP = 15_000;

export type ReconnectState = { phase: "waiting" | "checking" | "back"; attempts: number; nextIn: number };

async function ping(signal: AbortSignal): Promise<boolean> {
  try {
    const response = await fetch(`${API_PREFIX}${PING_PATH}`, { signal, cache: "no-store", credentials: "omit" });
    return response.ok;
  } catch {
    return false;
  }
}

/** Whether the API answers. Injectable, so the admin preview can simulate an outage. */
export type Probe = (signal: AbortSignal) => Promise<boolean>;

export function useReconnect(
  onBack: () => void,
  enabled = true,
  probe: Probe = ping,
): ReconnectState & { checkNow: () => void } {
  const [state, setState] = useState<ReconnectState>({ phase: "waiting", attempts: 0, nextIn: FIRST / 1000 });
  const delay = useRef(FIRST);
  const due = useRef(Date.now() + FIRST);
  const busy = useRef(false);
  /** Set once the API answers: one reload is enough, and later pings would ask for more. */
  const done = useRef(false);
  const back = useRef(onBack);
  back.current = onBack;
  const probeRef = useRef(probe);
  probeRef.current = probe;

  const check = useCallback(async (signal: AbortSignal) => {
    if (busy.current || done.current) return;
    busy.current = true;
    setState((s) => ({ ...s, phase: "checking" }));
    const ok = await probeRef.current(signal);
    busy.current = false;
    if (signal.aborted) return;
    if (ok) {
      done.current = true;
      setState((s) => ({ ...s, phase: "back", attempts: s.attempts + 1, nextIn: 0 }));
      back.current();
      return;
    }
    delay.current = Math.min(delay.current * 2, CAP);
    due.current = Date.now() + delay.current;
    setState((s) => ({ phase: "waiting", attempts: s.attempts + 1, nextIn: Math.ceil(delay.current / 1000) }));
  }, []);

  const controller = useRef<AbortController | null>(null);
  const checkNow = useCallback(() => {
    if (controller.current) void check(controller.current.signal);
  }, [check]);

  useEffect(() => {
    if (!enabled) return;
    const abort = new AbortController();
    controller.current = abort;
    due.current = Date.now() + delay.current;
    const tick = window.setInterval(() => {
      if (busy.current) return;
      const left = due.current - Date.now();
      if (left <= 0) void check(abort.signal);
      else setState((s) => (s.phase === "waiting" ? { ...s, nextIn: Math.ceil(left / 1000) } : s));
    }, 500);
    const soon = () => void check(abort.signal);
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
