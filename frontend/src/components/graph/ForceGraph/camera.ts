/**
 * The camera: zoom and pan with the wheel and a drag on the background, and
 * the moves the toolbar asks for — fit, zoom in and out, centre on a node.
 *
 * Moves are eased by hand over a few frames rather than with d3-transition,
 * which is not a dependency of the app; with reduced motion they jump.
 */
import type { Selection } from "d3-selection";
import { zoom as d3zoom, zoomIdentity, type D3ZoomEvent, type ZoomTransform } from "d3-zoom";

import type { Placed } from "./types";

/** Past this zoom every name is shown in `auto` label mode. */
export const NEAR = 1.6;
/** Below this zoom only the ringed records keep their names in `auto` label mode. */
export const FAR = 0.7;

export interface Camera {
  zoomBy: (factor: number) => void;
  fit: (nodes: Placed[]) => void;
  focus: (node: Placed) => void;
  /** True once the reader has zoomed or panned: the picture stops refitting itself. */
  touched: () => boolean;
}

export function camera(
  svg: SVGSVGElement,
  root: Selection<SVGSVGElement, unknown, null, undefined>,
  layer: Selection<SVGGElement, unknown, null, undefined>,
  size: () => { width: number; height: number },
): Camera {
  let moved = false;
  const still = window.matchMedia("(prefers-reduced-motion: reduce)").matches;
  const behaviour = d3zoom<SVGSVGElement, unknown>()
    // Given rather than read from the SVG's viewBox, which not every DOM has.
    .extent((): [[number, number], [number, number]] => {
      const { width, height } = size();
      return [[0, 0], [width, height]];
    })
    .scaleExtent([0.1, 8])
    .on("zoom", (event: D3ZoomEvent<SVGSVGElement, unknown>) => {
      if (event.sourceEvent) moved = true;
      const { k } = event.transform;
      layer.attr("transform", event.transform.toString());
      // Names keep their size on screen whatever the zoom (the stylesheet divides by this).
      layer.style("--nu-k", String(k));
      svg.parentElement?.setAttribute("data-near", String(k >= NEAR));
      svg.parentElement?.setAttribute("data-far", String(k < FAR));
    });
  root.call(behaviour);
  // Double-click is "open this record", so it must not also zoom.
  root.on("dblclick.zoom", null);

  let frame = 0;
  const go = (to: ZoomTransform) => {
    cancelAnimationFrame(frame);
    const from = (svg as unknown as { __zoom?: ZoomTransform }).__zoom ?? zoomIdentity;
    if (still) return void behaviour.transform(root, to);
    const started = performance.now();
    const step = (now: number) => {
      const t = Math.min(1, (now - started) / 320);
      const e = 1 - (1 - t) ** 3;
      const k = from.k + (to.k - from.k) * e;
      behaviour.transform(root, zoomIdentity.translate(from.x + (to.x - from.x) * e, from.y + (to.y - from.y) * e).scale(k));
      if (t < 1) frame = requestAnimationFrame(step);
    };
    frame = requestAnimationFrame(step);
  };

  return {
    zoomBy: (factor) => {
      const current = (svg as unknown as { __zoom?: ZoomTransform }).__zoom ?? zoomIdentity;
      const { width, height } = size();
      const k = Math.min(8, Math.max(0.1, current.k * factor));
      const cx = (width / 2 - current.x) / current.k;
      const cy = (height / 2 - current.y) / current.k;
      go(zoomIdentity.translate(width / 2 - cx * k, height / 2 - cy * k).scale(k));
    },
    fit: (nodes) => {
      if (nodes.length === 0) return;
      const { width, height } = size();
      const xs = nodes.flatMap((n) => [(n.x ?? 0) - n.size, (n.x ?? 0) + n.size]);
      const ys = nodes.flatMap((n) => [(n.y ?? 0) - n.size - 14, (n.y ?? 0) + n.size]);
      const [x0, x1, y0, y1] = [Math.min(...xs), Math.max(...xs), Math.min(...ys), Math.max(...ys)];
      const k = Math.min(2.2, (width - 48) / Math.max(1, x1 - x0), (height - 48) / Math.max(1, y1 - y0));
      go(zoomIdentity.translate(width / 2 - ((x0 + x1) / 2) * k, height / 2 - ((y0 + y1) / 2) * k).scale(k));
    },
    focus: (node) => {
      const { width, height } = size();
      const k = 2;
      go(zoomIdentity.translate(width / 2 - (node.x ?? 0) * k, height / 2 - (node.y ?? 0) * k).scale(k));
    },
    touched: () => moved,
  };
}
