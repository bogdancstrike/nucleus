/** Reading the live channel from a component: its state, its events, and whether to poll instead. */

import {
  useContext,
  useEffect,
  useRef
} from "react";
import { LiveContext, type LiveContextValue, type LiveMessage } from "./liveContext";

export function useLive(): LiveContextValue {
  return useContext(LiveContext);
}

/**
 * Run `handler` for every live message, for as long as the caller is mounted.
 *
 * The handler is read through a ref, so an inline arrow does not resubscribe
 * on every render — and a message arriving mid-render reaches the newest one.
 */
export function useLiveEvents(handler: (message: LiveMessage) => void): void {
  const { subscribe } = useContext(LiveContext);
  const current = useRef(handler);
  current.current = handler;
  useEffect(() => subscribe((message) => current.current(message)), [subscribe]);
}

/**
 * How often a query should poll, given the live channel's state.
 *
 * `false` while the socket is carrying updates — polling on top of a working
 * socket is the same data fetched twice — and the given interval when it is not.
 */
export function usePollInterval(whenPolling: number): number | false {
  const { shouldPoll } = useLive();
  return shouldPoll ? whenPolling : false;
}
