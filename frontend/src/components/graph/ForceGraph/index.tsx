/**
 * A graph of records, drawn with D3 (§50).
 *
 * D3 rather than ECharts here for one reason: this picture has to be
 * *interrogated*, not looked at. Zooming into a cluster, dragging a node out
 * of a knot, right-clicking it for what can be done with it and dimming
 * everything that is not a neighbour are the actions that turn a hairball into
 * an answer, and they need direct control of the simulation and of the SVG.
 * React owns the container and nothing inside it.
 *
 * What the picture encodes is the caller's choice (colour, size, ring, dashed
 * links); how it is arranged is the reader's — the `view` (organic, clusters,
 * radial, hierarchy, circle), the `order` along rings and rows, and the
 * display `settings`. A redraw starts from where every node already was, so a
 * change of view is a movement the reader can follow, and pins survive it.
 * With `prefers-reduced-motion` nothing animates.
 *
 * The page drives it through a `GraphController` ref: zoom, fit, focus a node,
 * lay it out again, pin and unpin, and take a picture.
 */

import { select } from "d3-selection";
import { forwardRef, useEffect, useImperativeHandle, useLayoutEffect, useMemo, useRef, useState } from "react";

import { drawGraph, type Scene, type Seed } from "./draw";
import { svgToPng } from "./exportImage";
import { degrees } from "./layouts";
import { DEFAULT_SETTINGS, type ForceGraphProps, type GraphController, type Placed } from "./types";

export type { ForceGraphProps, GraphController, GraphLink, GraphNode, GraphOrder, GraphSettings, GraphView, MenuPoint } from "./types";
export { DEFAULT_SETTINGS } from "./types";

export const ForceGraph = forwardRef<GraphController, ForceGraphProps>(function ForceGraph(
  {
    nodes,
    links,
    highlighted = null,
    spotlight = null,
    height = 520,
    charge = -180,
    onSelect,
    onOpen,
    onMenu,
    description,
    view = "organic",
    order = "group",
    settings = DEFAULT_SETTINGS,
    selected = null,
    fill = false,
  },
  ref,
) {
  const host = useRef<HTMLDivElement>(null);
  const svgRef = useRef<SVGSVGElement>(null);
  const scene = useRef<Scene | null>(null);
  const seed = useRef<Seed>(new Map());
  const [size, setSize] = useState({ width: 0, height });
  const degree = useMemo(() => degrees(nodes, links), [nodes, links]);
  const [generation, setGeneration] = useState(0);

  // The box it is drawn in: the container's width, and its height too when
  // filling. Measured, and drawn, before the browser paints.
  useLayoutEffect(() => {
    const element = host.current;
    if (!element) return undefined;
    const measure = () =>
      setSize((was) => {
        const next = { width: Math.max(element.clientWidth, 320), height: fill ? Math.max(element.clientHeight, 280) : height };
        return Math.abs(next.width - was.width) < 4 && Math.abs(next.height - was.height) < 4 ? was : next;
      });
    measure();
    if (typeof ResizeObserver === "undefined") return undefined;
    const watcher = new ResizeObserver(measure);
    watcher.observe(element);
    return () => watcher.disconnect();
  }, [fill, height]);

  useLayoutEffect(() => {
    const svg = svgRef.current;
    if (!svg || size.width === 0) return undefined;
    const built = drawGraph(svg, { width: size.width, height: size.height, nodes, links, charge, view, order, spacing: settings.spacing, settings, degree, seed: seed.current, onSelect, onOpen, onMenu });
    scene.current = built;
    return () => {
      built.engine.stop();
      seed.current = new Map(built.nodes.map((node: Placed) => [node.key, { x: node.x ?? 0, y: node.y ?? 0, pinned: node.fx != null }]));
      scene.current = null;
    };
  }, [nodes, links, charge, view, order, settings, degree, size, onSelect, onOpen, onMenu, generation]);

  // Dimming and the picked ring are classes on what is drawn, not a redraw.
  useEffect(() => {
    const svg = svgRef.current;
    if (!svg) return;
    const lit = spotlight && spotlight.length > 0 ? new Set(spotlight) : null;
    const dim = (node: Placed) => (lit ? !lit.has(node.key) : Boolean(highlighted) && node.group !== highlighted);
    const root = select(svg);
    root.selectAll<SVGGElement, Placed>("g.nu-force-node").classed("nu-dimmed", dim).classed("is-picked", (node) => node.key === selected);
    root
      .selectAll<SVGLineElement, { source: Placed; target: Placed }>("line")
      .classed("nu-dimmed", (link) => dim(link.source) && dim(link.target));
  }, [highlighted, spotlight, selected, nodes, links, view, order, settings, size, generation]);

  useImperativeHandle(
    ref,
    (): GraphController => ({
      zoomBy: (factor) => scene.current?.camera.zoomBy(factor),
      fit: () => scene.current && scene.current.camera.fit(scene.current.nodes),
      focus: (key) => {
        const node = scene.current?.nodes.find((each) => each.key === key);
        if (node) scene.current?.camera.focus(node);
      },
      relayout: () => {
        seed.current = new Map();
        setGeneration((value) => value + 1);
      },
      togglePin: (key) => {
        const node = scene.current?.nodes.find((each) => each.key === key);
        if (node) scene.current?.setPin(key, node.fx == null);
      },
      unpinAll: () => scene.current?.nodes.forEach((node) => node.fx != null && scene.current?.setPin(node.key, false)),
      pinned: () => scene.current?.nodes.filter((node) => node.fx != null).map((node) => node.key) ?? [],
      toImage: () => (svgRef.current ? svgToPng(svgRef.current) : Promise.reject(new Error("Nothing is drawn"))),
    }),
    [],
  );

  return (
    <div ref={host} className={`nu-force${fill ? " is-fill" : ""}`} data-testid="force-graph" data-near="false" data-far="false">
      <svg
        ref={svgRef}
        // A group rather than an image: every node inside is a `role="button"`
        // a keyboard can reach. The name still reads the whole summary aloud (§55).
        role="group"
        aria-label={description}
        height={size.height}
        width="100%"
        preserveAspectRatio="xMidYMid meet"
      />
    </div>
  );
});
