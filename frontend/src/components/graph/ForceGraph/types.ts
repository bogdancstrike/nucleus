import { type SimulationLinkDatum, type SimulationNodeDatum } from "d3-force";

/**
 * What this component draws. Deliberately *not* the shape of any one endpoint:
 * three different graphs on this page feed it — the record network, the map of
 * entity types, and one record's neighbours — and a component that knew about
 * all three would be three components sharing a file.
 */
export interface GraphNode {
  key: string;
  label: string;
  /** Radius in pixels, already decided by the caller. */
  size: number;
  color: string;
  /** The cluster this belongs to; dimming works on it. */
  group?: string;
  /** Drawn with a heavier outline — the records a picture is built around. */
  ring?: boolean;
  /** Shown on hover and read out to a screen reader. */
  title?: string;
  /** Labelled on the canvas. Everything else relies on hover and the panel. */
  labelled?: boolean;
  /** Double-click opens it; nodes without a page are select-only. */
  openable?: boolean;
}

export interface GraphLink {
  source: string;
  target: string;
  label?: string;
  /** Stroke width in pixels. */
  weight?: number;
  /** Crosses between clusters — drawn dashed, because it is the finding. */
  dashed?: boolean;
}

export interface Placed extends SimulationNodeDatum, GraphNode {}

export type Link = SimulationLinkDatum<Placed> & { label: string; dashed: boolean; weight: number };

export interface ForceGraphProps {
  nodes: GraphNode[];
  links: GraphLink[];
  /** The cluster being inspected; everything else is dimmed. */
  highlighted?: string | null;
  /**
   * Specific nodes to spotlight, when the thing being inspected is not a
   * cluster — the two ends of one relation, say. Takes precedence over
   * `highlighted`; both dim rather than hide, because a picture that removes
   * what you did not select stops being a picture of the whole.
   */
  spotlight?: string[] | null;
  height?: number;
  /** Pulls nodes apart. Lower for dense graphs, higher for sparse ones. */
  charge?: number;
  onSelect?: (key: string | null) => void;
  onOpen?: (key: string) => void;
  /** Right-click, or the menu key, on a node (`key`) or on the background (`null`). */
  onMenu?: (key: string | null, point: MenuPoint) => void;
  /** Describes the whole picture for a reader who cannot see it (§55). */
  description: string;
  view?: GraphView;
  order?: GraphOrder;
  settings?: GraphSettings;
  /** The node the reader picked: drawn with a ring of its own. */
  selected?: string | null;
  /** Fill the container's height instead of `height`. */
  fill?: boolean;
}

/** How the nodes are arranged. `organic` and `clusters` run the simulation; the rest are placed. */
export type GraphView = "organic" | "clusters" | "radial" | "hierarchy" | "circle";

/** The order nodes take along a ring, a row or a cluster's circle. */
export type GraphOrder = "group" | "degree" | "name";

/** What the reader can change about how the picture is drawn. */
export interface GraphSettings {
  /** `auto`: the caller's choice, plus every name once zoomed in. */
  labels: "auto" | "all" | "none";
  /** The relation's name on each link. */
  edgeLabels: boolean;
  /** An arrowhead at the end a link points to. */
  arrows: boolean;
  /** `given`: the caller's sizes; `degree`: by connections; `uniform`: all alike. */
  sizeBy: "given" | "degree" | "uniform";
  /** Space between nodes, as a multiple of the default (0.5–2). */
  spacing: number;
  /** A dropped node stays where it was put until unpinned. */
  pinOnDrag: boolean;
  /** Hovering a node lights its neighbours and dims the rest. */
  hoverFocus: boolean;
}

export const DEFAULT_SETTINGS: GraphSettings = {
  labels: "auto",
  edgeLabels: false,
  arrows: false,
  sizeBy: "given",
  spacing: 1,
  pinOnDrag: true,
  hoverFocus: true,
};

/** Where on screen a right-click (or the menu key) happened, relative to the graph. */
export interface MenuPoint {
  x: number;
  y: number;
}

/** What the page can do to the picture without redrawing it. */
export interface GraphController {
  zoomBy: (factor: number) => void;
  fit: () => void;
  /** Centre on one node and zoom to it. */
  focus: (key: string) => void;
  /** Lay it out again from scratch: pins dropped, camera fitted. */
  relayout: () => void;
  togglePin: (key: string) => void;
  unpinAll: () => void;
  pinned: () => string[];
  /** The picture as a PNG data URL, colours resolved. */
  toImage: () => Promise<string>;
}
