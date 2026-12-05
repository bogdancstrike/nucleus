import { type Simulation } from "d3-force";
import { select } from "d3-selection";

import { camera, type Camera } from "./camera";
import { interact } from "./interact";
import { simulate, type Arrangement } from "./physics";
import type { GraphLink, GraphNode, GraphSettings, Link, MenuPoint, Placed } from "./types";

/** Where a node was last time, so a redraw (a new view, a setting) starts from there. */
export type Seed = Map<string, { x: number; y: number; pinned: boolean }>;

export interface Scene {
  engine: Simulation<Placed, Link>;
  nodes: Placed[];
  camera: Camera;
  setPin: (key: string, pinned: boolean) => void;
  paint: () => void;
}

export interface DrawOptions extends Omit<Arrangement, "degree" | "warm"> {
  width: number;
  height: number;
  nodes: GraphNode[];
  links: GraphLink[];
  charge: number;
  settings: GraphSettings;
  degree: Map<string, number>;
  seed: Seed;
  onSelect?: (key: string | null) => void;
  onOpen?: (key: string) => void;
  onMenu?: (key: string | null, point: MenuPoint) => void;
}

let markers = 0;

function sized(node: GraphNode, settings: GraphSettings, degree: number): number {
  if (settings.sizeBy === "uniform") return 7;
  if (settings.sizeBy === "degree") return Math.min(24, 5 + Math.sqrt(degree) * 3);
  return node.size;
}

/**
 * Draw the graph into the SVG and start the simulation that lays it out:
 * links (with arrowheads and names when asked for), nodes with their labels
 * and pins, the handlers for both mouse buttons and the keyboard, dragging and
 * the camera. Graph coordinates are centred on 0,0; the camera fits them.
 */
export function drawGraph(svg: SVGSVGElement, options: DrawOptions): Scene {
  const { width, height, nodes, links: given, settings, degree, seed } = options;
  const placed: Placed[] = nodes.map((node, index) => {
    const was = seed.get(node.key);
    // New nodes start on a spiral, so the same graph settles the same way twice.
    const x = was?.x ?? Math.cos(index * 2.399) * (8 + index * 1.6);
    const y = was?.y ?? Math.sin(index * 2.399) * (8 + index * 1.6);
    return { ...node, size: sized(node, settings, degree.get(node.key) ?? 0), x, y, fx: was?.pinned ? x : null, fy: was?.pinned ? y : null };
  });
  const byKey = new Map(placed.map((node) => [node.key, node]));
  const links: Link[] = given
    .filter((link) => byKey.has(link.source) && byKey.has(link.target))
    .map((link) => ({ source: byKey.get(link.source)!, target: byKey.get(link.target)!, label: link.label ?? "", dashed: Boolean(link.dashed), weight: link.weight ?? 1 }));
  const warm = placed.length > 0 && placed.every((node) => seed.has(node.key));

  const root = select(svg);
  root.selectAll("*").remove();
  root.attr("viewBox", `0 0 ${width} ${height}`);
  const marker = `nu-arrow-${(markers += 1)}`;
  root
    .append("defs")
    .append("marker")
    .attr("id", marker)
    .attr("viewBox", "0 -4 8 8")
    .attr("refX", 8)
    .attr("markerWidth", 7)
    .attr("markerHeight", 7)
    .attr("orient", "auto")
    .append("path")
    .attr("class", "nu-force-arrow")
    .attr("d", "M0,-4L8,0L0,4");

  const layer = root.append("g").attr("class", "nu-force-camera");
  const line = layer
    .append("g")
    .selectAll<SVGLineElement, Link>("line")
    .data(links)
    .join("line")
    .attr("class", (link) => (link.dashed ? "nu-force-link nu-force-bridge" : "nu-force-link"))
    .attr("stroke-width", (link) => link.weight)
    .attr("marker-end", settings.arrows ? `url(#${marker})` : null);
  line.append("title").text((link) => link.label);
  const edgeText = layer
    .append("g")
    .selectAll<SVGTextElement, Link>("text")
    .data(settings.edgeLabels ? links.filter((link) => link.label) : [])
    .join("text")
    .attr("class", "nu-force-edge-label")
    .attr("text-anchor", "middle")
    .text((link) => (link.label.length > 24 ? `${link.label.slice(0, 23)}…` : link.label));

  const group = layer
    .append("g")
    .selectAll<SVGGElement, Placed>("g")
    .data(placed, (node) => node.key)
    .join("g")
    .attr("class", "nu-force-node")
    .attr("data-key", (node) => node.key)
    .attr("tabindex", 0)
    .attr("role", "button")
    .attr("aria-label", (node) => node.title ?? node.label);
  group.append("circle").attr("class", "nu-force-dot").attr("r", (node) => node.size).attr("fill", (node) => node.color).attr("stroke-width", (node) => (node.ring ? 2.5 : 1));
  group
    .append("text")
    // `auto`: the caller's few (the ringed ones always, the rest once not far out), every name once near.
    .attr("class", (node) => (settings.labels !== "auto" ? "nu-force-label" : !node.labelled ? "nu-force-label is-extra" : node.ring ? "nu-force-label" : "nu-force-label is-minor"))
    .attr("dy", (node) => -node.size - 4)
    .attr("text-anchor", "middle")
    .text((node) => (settings.labels === "none" ? "" : node.label));
  group.append("circle").attr("class", "nu-force-pin").attr("r", 3).attr("cx", (node) => node.size * 0.75).attr("cy", (node) => -node.size * 0.75);
  group.append("title").text((node) => node.title ?? node.label);

  const engine = simulate(placed, links, { ...options, warm }, options.charge);
  const view = camera(svg, root, layer, () => ({ width, height }));

  const end = (link: Link, side: "x" | "y", tip: boolean) => {
    const a = link.source as Placed;
    const b = link.target as Placed;
    if (!tip || !settings.arrows) return (tip ? b : a)[side] ?? 0;
    // Stop at the target's edge, or the arrowhead hides under the circle.
    const dx = (b.x ?? 0) - (a.x ?? 0);
    const dy = (b.y ?? 0) - (a.y ?? 0);
    const length = Math.hypot(dx, dy) || 1;
    return (b[side] ?? 0) - ((side === "x" ? dx : dy) / length) * (b.size + 2);
  };
  const paint = () => {
    line.attr("x1", (l) => end(l, "x", false)).attr("y1", (l) => end(l, "y", false)).attr("x2", (l) => end(l, "x", true)).attr("y2", (l) => end(l, "y", true));
    edgeText
      .attr("x", (l) => (((l.source as Placed).x ?? 0) + ((l.target as Placed).x ?? 0)) / 2)
      .attr("y", (l) => (((l.source as Placed).y ?? 0) + ((l.target as Placed).y ?? 0)) / 2);
    group.attr("transform", (node) => `translate(${node.x ?? 0},${node.y ?? 0})`).classed("is-pinned", (node) => node.fx != null);
  };

  const still = window.matchMedia("(prefers-reduced-motion: reduce)").matches;
  if (still) {
    // Solved before the first paint: somebody who asked for no movement did not ask for slower movement.
    engine.stop();
    for (let step = 0; step < 320; step += 1) engine.tick();
    paint();
    view.fit(placed);
  } else {
    engine.on("tick", paint).on("end", () => {
      if (!view.touched()) view.fit(placed);
    });
    // Fit early, so the reader is not shown the first frames off to one side.
    window.setTimeout(() => {
      if (!view.touched()) view.fit(placed);
    }, warm ? 0 : 450);
  }

  interact(svg, root, group, links, engine, settings, options);
  const setPin = (key: string, pinned: boolean) => {
    const node = byKey.get(key);
    if (!node) return;
    node.fx = pinned ? node.x : null;
    node.fy = pinned ? node.y : null;
    if (!pinned) engine.alpha(0.2).restart();
    paint();
  };
  return { engine, nodes: placed, camera: view, setPin, paint };
}
