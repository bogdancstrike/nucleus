import type { ReactNode } from "react";
import { Button, Typography } from "antd";
import { CopyOutlined } from "@ant-design/icons";
import { Link } from "react-router-dom";

import type { ProblemKind } from "./problems";

/**
 * The correlation id, rendered so it can leave the screen.
 *
 * Selectable text *and* a copy button: the id is thirty-two characters of hex
 * and reading it off a screen into a chat window is how it arrives wrong.
 */
export function Reference({ correlationId }: { correlationId: string }) {
  return (
    <div className="nu-problem-ref" data-testid="problem-reference">
      <Typography.Text type="secondary">Reference</Typography.Text>
      <Typography.Text code copyable={{ icon: <CopyOutlined />, tooltips: false }}>
        {correlationId}
      </Typography.Text>
    </div>
  );
}

/** "Back to home", routed inside the shell and a real navigation outside it. */
export function HomeButton({
  standalone,
  type,
}: {
  standalone: boolean;
  type: "default" | "primary";
}) {
  const button = <Button type={type}>Back to home</Button>;
  if (standalone) return <a href="/">{button}</a>;
  return <Link to="/">{button}</Link>;
}

/** The title with its last word in the accent, the design's emphasis. */
export function emphasiseLast(title: string): ReactNode {
  const at = title.lastIndexOf(" ");
  if (at < 0) return title;
  return (
    <>
      {title.slice(0, at + 1)}
      <em className="nx-em">{title.slice(at + 1)}</em>
    </>
  );
}

/** The short code in the eyebrow pill. */
export const EYEBROW_CODE: Record<ProblemKind, string> = {
  unauthorized: "401", forbidden: "403", not_found: "404", server: "500", maintenance: "503",
  session_expired: "440", switched_off: "OFF",
};

/** What kind of problem it is, in two or three words. */
export const EYEBROW: Record<ProblemKind, string> = {
  unauthorized: "Not signed in", forbidden: "No access", not_found: "Page not found", server: "Server error",
  maintenance: "Maintenance", session_expired: "Session expired", switched_off: "Feature switched off",
};

/** The status line in the boot screen's top bar. */
export const STATUS_LINE: Record<ProblemKind, string> = {
  unauthorized: "Sign-in needed", forbidden: "Access restricted", not_found: "Platform online", server: "Incident on this page",
  maintenance: "Service interruption", session_expired: "Signed out", switched_off: "Platform online",
};

/** The colour of the eyebrow and status dot. */
export const TONE: Record<ProblemKind, "info" | "warning" | "danger"> = {
  unauthorized: "warning", forbidden: "warning", not_found: "info", server: "danger", maintenance: "warning",
  session_expired: "info", switched_off: "info",
};
