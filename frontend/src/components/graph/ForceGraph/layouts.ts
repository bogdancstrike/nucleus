/**
 * Where each view puts the nodes — pure functions, so the arrangements can be
 * tested without a browser.
 *
 * Only the placed views (`radial`, `hierarchy`, `circle`) return positions; the
 * `clusters` view returns a centre per group for the simulation to pull
 * towards, and `organic` needs nothing. Distances are in graph units: the
 * camera fits whatever comes out to the screen, so a 200-node circle may be
 * larger than the canvas without anything being cut off.
 */
import type { GraphLink, GraphNode, GraphOrder } from "./types";

export interface Point {
  x: number;
  y: number;
}

/** Distinct neighbours per node, ignoring links to nodes that are not drawn. */
export function degrees(nodes: GraphNode[], links: GraphLink[]): Map<string, number> {
  const known = new Set(nodes.map((node) => node.key));
  const seen = new Map<string, Set<string>>(nodes.map((node) => [node.key, new Set<string>()]));
  for (const link of links) {
    if (!known.has(link.source) || !known.has(link.target) || link.source === link.target) continue;
    seen.get(link.source)!.add(link.target);
    seen.get(link.target)!.add(link.source);
  }
  return new Map([...seen].map(([key, set]) => [key, set.size]));
}

/** Each node's neighbours, both directions. */
export function neighbours(links: GraphLink[]): Map<string, Set<string>> {
  const out = new Map<string, Set<string>>();
  const add = (a: string, b: string) => {
    if (!out.has(a)) out.set(a, new Set());
    out.get(a)!.add(b);
  };
  for (const link of links) {
    add(link.source, link.target);
    add(link.target, link.source);
  }
  return out;
}

/** The nodes in the reader's chosen order: by group, by connections (most first) or by name. */
export function ordered(nodes: GraphNode[], order: GraphOrder, degree: Map<string, number>): GraphNode[] {
  const byName = (a: GraphNode, b: GraphNode) => a.label.localeCompare(b.label);
  const byDegree = (a: GraphNode, b: GraphNode) => (degree.get(b.key) ?? 0) - (degree.get(a.key) ?? 0) || byName(a, b);
  const sorted = [...nodes];
  if (order === "name") return sorted.sort(byName);
  if (order === "degree") return sorted.sort(byDegree);
  return sorted.sort((a, b) => (a.group ?? "").localeCompare(b.group ?? "") || byDegree(a, b));
}

/**
 * Hops from the roots — the ringed nodes, or failing those the best-connected
 * one. A node no root reaches sits one step past the furthest that is.
 */
export function hops(nodes: GraphNode[], links: GraphLink[], degree: Map<string, number>): Map<string, number> {
  const ringed = nodes.filter((node) => node.ring).map((node) => node.key);
  const best = [...nodes].sort((a, b) => (degree.get(b.key) ?? 0) - (degree.get(a.key) ?? 0))[0];
  const roots = ringed.length > 0 ? ringed : best ? [best.key] : [];
  const near = neighbours(links);
  const depth = new Map<string, number>(roots.map((key) => [key, 0]));
  let frontier = roots;
  while (frontier.length > 0) {
    const next: string[] = [];
    for (const key of frontier) {
      for (const other of near.get(key) ?? []) {
        if (depth.has(other)) continue;
        depth.set(other, depth.get(key)! + 1);
        next.push(other);
      }
    }
    frontier = next;
  }
  const furthest = Math.max(0, ...depth.values());
  for (const node of nodes) if (!depth.has(node.key)) depth.set(node.key, furthest + 1);
  return depth;
}

function byDepth(nodes: GraphNode[], depth: Map<string, number>): GraphNode[][] {
  const rows: GraphNode[][] = [];
  for (const node of nodes) (rows[depth.get(node.key) ?? 0] ??= []).push(node);
  return rows.filter(Boolean);
}

/** Evenly round a circle that grows with the number of nodes, so they never touch. */
export function circle(nodes: GraphNode[], gap: number): Map<string, Point> {
  const radius = Math.max(120, (nodes.length * gap) / (2 * Math.PI));
  return new Map(
    nodes.map((node, index) => {
      const angle = (index / Math.max(1, nodes.length)) * 2 * Math.PI - Math.PI / 2;
      return [node.key, { x: Math.cos(angle) * radius, y: Math.sin(angle) * radius }];
    }),
  );
}

/** Rings by hop distance: the roots in the middle, each hop one ring out. */
export function radial(nodes: GraphNode[], depth: Map<string, number>, gap: number): Map<string, Point> {
  const out = new Map<string, Point>();
  let radius = 0;
  byDepth(nodes, depth).forEach((ring, index) => {
    // Wide enough for the ring's nodes, and always clear of the one inside.
    radius = index === 0 && ring.length === 1 ? 0 : Math.max(radius + gap * 2.4, (ring.length * gap) / (2 * Math.PI));
    ring.forEach((node, at) => {
      const angle = (at / ring.length) * 2 * Math.PI - Math.PI / 2;
      out.set(node.key, { x: Math.cos(angle) * radius, y: Math.sin(angle) * radius });
    });
  });
  return out;
}

/** Rows by hop distance, top to bottom, each row centred. */
export function hierarchy(nodes: GraphNode[], depth: Map<string, number>, gap: number): Map<string, Point> {
  const out = new Map<string, Point>();
  byDepth(nodes, depth).forEach((row, index) => {
    const width = (row.length - 1) * gap;
    row.forEach((node, at) => out.set(node.key, { x: at * gap - width / 2, y: index * gap * 2.6 }));
  });
  return out;
}

/** A centre per group, the biggest groups first round a circle, for the simulation to pull towards. */
export function clusterCentres(nodes: GraphNode[], gap: number): Map<string, Point> {
  const sizes = new Map<string, number>();
  for (const node of nodes) sizes.set(node.group ?? "", (sizes.get(node.group ?? "") ?? 0) + 1);
  const groups = [...sizes].sort((a, b) => b[1] - a[1]).map(([group]) => group);
  if (groups.length <= 1) return new Map(groups.map((group) => [group, { x: 0, y: 0 }]));
  const largest = Math.max(...sizes.values());
  const radius = Math.max(160, Math.sqrt(nodes.length) * gap * 1.6, Math.sqrt(largest) * gap * 1.2);
  return new Map(
    groups.map((group, index) => {
      const angle = (index / groups.length) * 2 * Math.PI - Math.PI / 2;
      return [group, { x: Math.cos(angle) * radius, y: Math.sin(angle) * radius }];
    }),
  );
}
