import { QueryClientProvider } from "@tanstack/react-query";
import { act, render, screen } from "@testing-library/react";
import { App as AntApp } from "antd";
import { afterEach, beforeEach, describe, expect, it, vi } from "vitest";

import { setTokenProvider } from "@/api/client";
import { makeQueryClient } from "@/test/render";

import { LiveProvider, useLive, usePollInterval } from "./LiveProvider";
import { isRefusal } from "./socket";

/**
 * The live channel (§17): one socket, a status the rest of the app polls by,
 * and toasts that are a nudge rather than a flood.
 *
 * jsdom has no WebSocket, so a fake one records what the provider did with it
 * and lets the test play the server's part — open, message, close.
 */

const preferences = {
  notifications: {
    popups: "all" as "all" | "important" | "none",
    popup_categories: [] as string[],
    sound: false,
    popup_seconds: 4,
    popup_placement: "bottomRight",
    popup_style: "full" as "full" | "compact",
  },
};

vi.mock("@/settings/PreferencesProvider", () => ({
  usePreferences: () => ({ preferences }),
}));

const chime = vi.fn<() => void>();
vi.mock("@/lib/chime", () => ({
  chime: () => {
    chime();
  },
}));

class FakeSocket {
  static instances: FakeSocket[] = [];
  static throwOnCreate = false;
  url: string;
  protocols: string[];
  sent: string[] = [];
  closed = false;
  onopen: (() => void) | null = null;
  onmessage: ((event: { data: string }) => void) | null = null;
  onerror: (() => void) | null = null;
  onclose: (() => void) | null = null;

  constructor(url: string, protocols: string[]) {
    if (FakeSocket.throwOnCreate) throw new Error("blocked by a proxy");
    this.url = url;
    this.protocols = protocols;
    FakeSocket.instances.push(this);
  }

  send(message: string) {
    this.sent.push(message);
  }

  close() {
    if (this.closed) return;
    this.closed = true;
    this.onclose?.();
  }
}

function Probe() {
  const live = useLive();
  const interval = usePollInterval(30_000);
  return (
    <div>
      <span data-testid="status">{live.status}</span>
      <span data-testid="received">{live.received}</span>
      <span data-testid="interval">{String(interval)}</span>
    </div>
  );
}

function renderLive() {
  const client = makeQueryClient();
  const invalidate = vi.spyOn(client, "invalidateQueries");
  const view = render(
    <QueryClientProvider client={client}>
      <AntApp>
        <LiveProvider>
          <Probe />
        </LiveProvider>
      </AntApp>
    </QueryClientProvider>,
  );
  return { ...view, invalidate };
}

async function flush() {
  await act(async () => {
    await Promise.resolve();
    await Promise.resolve();
  });
}

function notification(id: string, extra: Record<string, unknown> = {}) {
  return JSON.stringify({
    type: "notification",
    data: {
      id,
      title: `Title ${id}`,
      body: `Body ${id}`,
      severity: "WARNING",
      category: "SYSTEM",
      ...extra,
    },
  });
}

beforeEach(() => {
  vi.useFakeTimers({ shouldAdvanceTime: true });
  FakeSocket.instances = [];
  FakeSocket.throwOnCreate = false;
  vi.stubGlobal("WebSocket", FakeSocket);
  setTokenProvider(() => "token-123");
  Object.assign(preferences.notifications, {
    popups: "all",
    popup_categories: [],
    sound: false,
    popup_style: "full",
  });
  chime.mockReset();
});

afterEach(() => {
  vi.useRealTimers();
  vi.unstubAllGlobals();
  setTokenProvider(() => null);
});

describe("the live channel", () => {

  it("backs off from a server that keeps refusing, rather than retrying every second", async () => {
    renderLive();
    await flush();
    const refuse = (socket: FakeSocket) => {
      act(() => socket.onopen?.());
      act(() => socket.onmessage?.({ data: JSON.stringify({ type: "error", error: "unauthorized" }) }));
      act(() => socket.close());
    };
    refuse(FakeSocket.instances[0]!);
    await act(async () => {
      await vi.advanceTimersByTimeAsync(1_000);
    });
    await flush();
    expect(FakeSocket.instances).toHaveLength(2);
    refuse(FakeSocket.instances[1]!);
    // The second refusal waits the second step of the backoff, not the first.
    await act(async () => {
      await vi.advanceTimersByTimeAsync(1_000);
    });
    await flush();
    expect(FakeSocket.instances).toHaveLength(2);
    await act(async () => {
      await vi.advanceTimersByTimeAsync(1_000);
    });
    await flush();
    expect(FakeSocket.instances).toHaveLength(3);
  });

  it("knows a refusal frame from a notification that mentions the word", () => {
    expect(isRefusal(JSON.stringify({ type: "error", error: "unauthorized" }))).toBe(true);
    expect(isRefusal(notification("n-1", { title: "unauthorized" }))).toBe(false);
    expect(isRefusal('{"unauthorized"')).toBe(false);
    expect(isRefusal("ping")).toBe(false);
  });

  it("treats a silent socket as dead", async () => {
    renderLive();
    await flush();
    const socket = FakeSocket.instances[0]!;
    act(() => socket.onopen?.());
    await act(async () => {
      await vi.advanceTimersByTimeAsync(90_000);
    });
    expect(socket.closed).toBe(true);
    expect(screen.getByTestId("status")).toHaveTextContent("polling");
  });

  it("polls when there is no token yet, or the socket cannot be built", async () => {
    setTokenProvider(() => null);
    renderLive();
    await flush();
    expect(screen.getByTestId("status")).toHaveTextContent("polling");
    expect(FakeSocket.instances).toHaveLength(0);

    setTokenProvider(() => "later");
    FakeSocket.throwOnCreate = true;
    await act(async () => {
      await vi.advanceTimersByTimeAsync(1_000);
    });
    await flush();
    expect(screen.getByTestId("status")).toHaveTextContent("polling");
  });

  it("closes its socket when it unmounts, without reconnecting", async () => {
    const { unmount } = renderLive();
    await flush();
    const socket = FakeSocket.instances[0]!;
    unmount();
    expect(socket.closed).toBe(true);
    await act(async () => {
      await vi.advanceTimersByTimeAsync(60_000);
    });
    expect(FakeSocket.instances).toHaveLength(1);
  });

  it("outside the provider, says to poll", () => {
    render(<Probe />);
    expect(screen.getByTestId("status")).toHaveTextContent("polling");
  });});
