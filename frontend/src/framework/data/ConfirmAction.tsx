import { App as AntApp, Button, Popconfirm, type ButtonProps } from "antd";
import { useState, type ReactNode } from "react";

import { errorText } from "@/lib/errors";

export interface ConfirmActionProps extends Omit<ButtonProps, "onClick" | "loading" | "title"> {
  /** The button's label. */
  children: ReactNode;
  /** The question: "Delete this view?" Needed unless `skipConfirm`. */
  title?: ReactNode;
  /** What happens if they say yes, when it is not obvious: "Anyone it is shared with loses it." */
  description?: ReactNode;
  /** The work: a mutation's `mutateAsync`, or any promise. */
  action: () => Promise<unknown>;
  /** The toast on success; none when omitted. */
  success?: ReactNode;
  /**
   * The toast's opening on failure: "Could not delete the view". The server's
   * reason follows it. `false` when the mutation already says so in its own
   * `onError` — one failure, one toast.
   */
  failure?: string | false;
  /** The decline button's label: "Keep it" reads better than "Cancel" when the action *is* a cancel. */
  cancelText?: ReactNode;
  /** The confirm button's label; the button's own label by default. */
  okText?: ReactNode;
  /** Skip the question — for the same button in a place that has already asked. */
  skipConfirm?: boolean;
}

/**
 * A button that asks before it acts, shows that it is acting, and says how it
 * went.
 *
 * ```tsx
 * <ConfirmAction danger title="Delete this view?" action={() => remove.mutateAsync(id)} success="View deleted">
 *   Delete
 * </ConfirmAction>
 * ```
 *
 * The button stays busy until the promise settles — so a second click cannot
 * send a second request — and a destructive (`danger`) action's confirm
 * button is red too, because the question is the last moment to notice.
 */
export function ConfirmAction({ children, title, description, action, success, failure = "That did not work", okText, cancelText = "Cancel", skipConfirm, danger, ...button }: ConfirmActionProps) {
  const { message } = AntApp.useApp();
  const [busy, setBusy] = useState(false);
  const run = async () => {
    setBusy(true);
    try {
      await action();
      if (success) void message.success(success);
    } catch (error) {
      if (failure !== false) void message.error(`${failure}: ${errorText(error)}`);
    } finally {
      setBusy(false);
    }
  };
  const trigger = (
    <Button {...button} danger={danger} loading={busy} onClick={skipConfirm ? () => void run() : undefined}>
      {children}
    </Button>
  );
  if (skipConfirm) return trigger;
  return (
    <Popconfirm title={title ?? "Are you sure?"} description={description} okText={okText ?? children} okButtonProps={{ danger }} cancelText={cancelText} onConfirm={run}>
      {trigger}
    </Popconfirm>
  );
}
