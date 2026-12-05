import { Segmented } from "antd";

import { isReading, type KnowledgeDocument } from "@/api/knowledge";

export type StatusView = "all" | "ready" | "reading" | "failed";

/** Whether a document belongs in a status view. */
export function inView(document: KnowledgeDocument, view: StatusView): boolean {
  if (view === "ready") return document.status === "READY";
  if (view === "failed") return document.status === "FAILED" || document.stalled;
  if (view === "reading") return isReading(document);
  return true;
}

/**
 * The documents by where their reading stands, with a count on each: all,
 * ready to ask, still being read, and failed (or stalled). A view with nothing
 * in it is not offered, so "Failed · 0" never takes up room.
 */
export function StatusFilter({
  documents,
  value,
  onChange,
}: {
  documents: KnowledgeDocument[];
  value: StatusView;
  onChange: (view: StatusView) => void;
}) {
  const count = (view: StatusView) => documents.filter((item) => inView(item, view)).length;
  const views: { value: StatusView; label: string }[] = [
    { value: "all", label: `All · ${documents.length}` },
    { value: "ready", label: `Ready · ${count("ready")}` },
    { value: "reading", label: `Being read · ${count("reading")}` },
    { value: "failed", label: `Failed · ${count("failed")}` },
  ];
  const shown = views.filter((view) => view.value === "all" || view.value === value || count(view.value) > 0);
  if (shown.length < 3) return null;
  return (
    <Segmented
      size="small"
      value={value}
      onChange={(next) => onChange(next as StatusView)}
      options={shown}
      className="nx-kn-statusfilter"
      data-testid="documents-status"
    />
  );
}
