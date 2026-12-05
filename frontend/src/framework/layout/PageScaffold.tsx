import type { InputProps } from "antd";
import type { ReactNode } from "react";

import { ListBar, ListPanel } from "@/components/listing/ListBar";
import { PageHeader } from "@/components/PageHeader";

export interface PageScaffoldProps {
  /** The page's name. Wrap one word in `<em>` for the accent. */
  title: ReactNode;
  /** One line of context: counts, scope, freshness. */
  subtitle?: ReactNode;
  /** Buttons on the right of the header; the primary one last. */
  actions?: ReactNode;
  /** A status or count beside the title. */
  tag?: ReactNode;
  /** A back button before the title. */
  onBack?: () => void;
  /** The free-text search at the start of the toolbar. */
  search?: InputProps & { "aria-label": string };
  /** The toolbar's own filters, after the search. No toolbar when neither is given. */
  toolbar?: ReactNode;
  /** Something between the toolbar and the body — a metric strip, a notice. */
  banner?: ReactNode;
  /** The body. */
  children: ReactNode;
  /**
   * `table`: the body is a list, in the glass panel that fills the window and
   * scrolls under a sticky header. `plain`: the body draws its own surfaces
   * (cards, a grid of panels).
   */
  body?: "table" | "plain";
  /** The page's own class, for its styles: `nx-ad--jobs`. */
  className?: string;
  /** For tests and tours. */
  "data-testid"?: string;
}

/**
 * A page's frame: the header, a toolbar, the body in its glass panel.
 *
 * ```tsx
 * <PageScaffold title={<>Background <em>jobs</em></>} search={{ placeholder: "Search jobs", "aria-label": "Search jobs", value, onChange }} toolbar={<StatusFilter />}>
 *   <DataTable … />
 * </PageScaffold>
 * ```
 *
 * The same three pieces every list page wrote out by hand, with the layout
 * contract they need on a desk — the panel takes the rest of the window and
 * scrolls inside it, the table header stays put — and the stacked one on a
 * tablet and a phone, where the page scrolls instead.
 */
export function PageScaffold({ title, subtitle, actions, tag, onBack, search, toolbar, banner, children, body = "table", className, ...rest }: PageScaffoldProps) {
  return (
    <div className={`nu-fill nx-ad${className ? ` ${className}` : ""}`} data-testid={rest["data-testid"]}>
      <PageHeader title={title} subtitle={subtitle} actions={actions} tag={tag} onBack={onBack} />
      {(search || toolbar) && <ListBar search={search}>{toolbar}</ListBar>}
      {banner}
      {body === "table" ? <ListPanel>{children}</ListPanel> : children}
    </div>
  );
}
