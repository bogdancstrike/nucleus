/** The live channel's shared shape: its status, its messages, the context the provider fills, and the reconnect timings. */

import {
  createContext
} from "react";

/** Whether the channel is open, still opening, or given up on in favour of polling. */
export type LiveStatus = "connecting" | "live" | "polling";

/** Any message the server sent: a notification, or a hint (§47). */
export interface LiveMessage {
  type?: string;
  [key: string]: unknown;
}

export type LiveListener = (message: LiveMessage) => void;

export interface LiveContextValue {
  status: LiveStatus;
  /** True while the socket is not carrying updates, so callers must poll. */
  shouldPoll: boolean;
  /** How many messages this session has delivered — diagnostics and tests. */
  received: number;
  /**
   * Hear every message on the channel — chat's new lines, reactions, typing
   * and presence ride the same socket as notifications. Returns the
   * unsubscribe. A listener gets the parsed message and decides for itself
   * whether it is one it cares about.
   */
  subscribe: (listener: LiveListener) => () => void;
}

export const LiveContext = createContext<LiveContextValue>({
  status: "polling",
  shouldPoll: true,
  received: 0,
  subscribe: () => () => undefined,
});

/** Reconnect delays, in milliseconds. The last one repeats. */
export const BACKOFF = [1_000, 2_000, 5_000, 10_000, 30_000];

/** Cap on how long a socket may stay silent before it is treated as dead. */
export const SILENCE_LIMIT_MS = 90_000;
