/**
 * The live previews on the tour's stops: each a small, real rendering of the
 * page's key component — the rule builder, an insight, a widget grid, a board,
 * a workflow graph — fed static sample data from beside it. Nothing is fetched
 * and nothing is saved.
 *
 * Every preview is its own chunk, loaded when its stop is shown, so the tour
 * pays only for the one on screen. A preview that throws falls back to a line
 * of text rather than taking the stop down with it.
 */
import { Skeleton } from "antd";
import "@/styles/onboarding.css";
import { Component, lazy, Suspense, type ComponentType, type LazyExoticComponent, type ReactNode } from "react";

export type LivePreview =
  | "insight" | "rules" | "records" | "search" | "analytics" | "report" | "chart-builder"
  | "world-map" | "widgets" | "kanban" | "calendar" | "workflow" | "approvals" | "form" | "notifications"
  | "chat" | "files" | "import" | "activity" | "health" | "audit" | "palette" | "admin" | "roles";

type Loader = () => Promise<{ default: ComponentType }>;

const LOADERS: Record<LivePreview, Loader> = {
  insight: () => import("./InsightPreview"),
  rules: () => import("./RulesPreview"),
  records: () => import("./RecordsPreview"),
  search: () => import("./SearchPreview"),
  analytics: () => import("./AnalyticsPreview"),
  report: () => import("./ReportPreview"),
  "chart-builder": () => import("./ChartBuilderPreview"),
  "world-map": () => import("./WorldMapPreview"),
  widgets: () => import("./WidgetsPreview"),
  kanban: () => import("./KanbanPreview"),
  calendar: () => import("./CalendarPreview"),
  workflow: () => import("./WorkflowPreview"),
  approvals: () => import("./ApprovalsPreview"),
  form: () => import("./FormPreview"),
  notifications: () => import("./NotificationsPreview"),
  chat: () => import("./ChatPreview"),
  files: () => import("./FilesPreview"),
  import: () => import("./ImportPreview"),
  activity: () => import("./ActivityPreview"),
  health: () => import("./HealthPreview"),
  audit: () => import("./AuditPreview"),
  palette: () => import("./PalettePreview"),
  admin: () => import("./AdminPreview"),
  roles: () => import("./RolesPreview"),
};

export const LIVE_PREVIEWS = Object.keys(LOADERS) as LivePreview[];

const LAZY = new Map<LivePreview, LazyExoticComponent<ComponentType>>();
function lazyFor(name: LivePreview) {
  let found = LAZY.get(name);
  if (!found) {
    found = lazy(LOADERS[name]);
    LAZY.set(name, found);
  }
  return found;
}

/** Loads every preview module — for tests that want each one checked. */
export const loadPreview = (name: LivePreview) => LOADERS[name]();

class Fallback extends Component<{ children: ReactNode }, { failed: boolean }> {
  state = { failed: false };
  static getDerivedStateFromError() {
    return { failed: true };
  }
  render() {
    return this.state.failed ? <p className="nx-ob-live-failed">The preview could not be drawn — the page itself is a click away.</p> : this.props.children;
  }
}

/** One stop's live preview, framed and labelled as sample data. */
export function LivePreviewFrame({ name }: { name: LivePreview }) {
  const Preview = lazyFor(name);
  return (
    <figure className="nx-ob-preview nx-ob-live" data-testid="guide-live-preview" data-preview={name}>
      <figcaption>
        <span>A preview of the page, drawn by its own components with sample data</span>
      </figcaption>
      <div className="nx-ob-live-body">
        <Fallback>
          <Suspense fallback={<Skeleton active paragraph={{ rows: 4 }} />}>
            <Preview />
          </Suspense>
        </Fallback>
      </div>
    </figure>
  );
}
