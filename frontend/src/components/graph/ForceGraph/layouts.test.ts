import { describe, expect, it } from "vitest";

import { circle, clusterCentres, degrees, hierarchy, hops, neighbours, ordered, radial } from "./layouts";
import type { GraphLink, GraphNode } from "./types";

const node = (key: string, group = "a", extra: Partial<GraphNode> = {}): GraphNode => ({ key, label: key.toUpperCase(), size: 6, color: "x", group, ...extra });
const nodes = [node("hub", "a", { ring: true }), node("b"), node("c", "b"), node("d", "b"), node("far", "c"), node("alone", "c")];
const links: GraphLink[] = [
  { source: "hub", target: "b" },
  { source: "hub", target: "c" },
  { source: "c", target: "d" },
  { source: "d", target: "far" },
  { source: "hub", target: "b" },
  { source: "ghost", target: "hub" },
];

describe("graph layouts", () => {
  it("counts distinct neighbours, ignoring repeats and nodes that are not drawn", () => {
    const degree = degrees(nodes, links);
    expect(degree.get("hub")).toBe(2);
    expect(degree.get("alone")).toBe(0);
    expect(neighbours(links).get("hub")).toEqual(new Set(["b", "c", "ghost"]));
  });

  it("orders by group, by connections or by name", () => {
    const degree = degrees(nodes, links);
    expect(ordered(nodes, "name", degree).map((n) => n.key)).toEqual(["alone", "b", "c", "d", "far", "hub"]);
    expect(ordered(nodes, "degree", degree)[0]!.key).toMatch(/hub|c|d/);
    expect(ordered(nodes, "group", degree).map((n) => n.group)).toEqual(["a", "a", "b", "b", "c", "c"]);
  });

  it("measures hops from the ringed record, and puts the unreachable one past the furthest", () => {
    const depth = hops(nodes, links, degrees(nodes, links));
    expect(depth.get("hub")).toBe(0);
    expect(depth.get("d")).toBe(2);
    expect(depth.get("far")).toBe(3);
    expect(depth.get("alone")).toBe(4);
  });

  it("falls back to the best-connected node when none is ringed", () => {
    const plain = nodes.map((n) => ({ ...n, ring: false }));
    const depth = hops(plain, links, degrees(plain, links));
    expect([...depth.values()].filter((d) => d === 0)).toHaveLength(1);
  });

  it("puts the centre in the middle of the radial view and each hop further out", () => {
    const depth = hops(nodes, links, degrees(nodes, links));
    const at = radial(nodes, depth, 30);
    const r = (key: string) => Math.hypot(at.get(key)!.x, at.get(key)!.y);
    expect(r("hub")).toBe(0);
    expect(r("b")).toBeLessThan(r("d"));
    expect(r("d")).toBeLessThan(r("far"));
  });

  it("lays the tree out in rows by hop, each row centred", () => {
    const depth = hops(nodes, links, degrees(nodes, links));
    const at = hierarchy(nodes, depth, 30);
    expect(at.get("hub")).toEqual({ x: 0, y: 0 });
    expect(at.get("b")!.y).toBe(at.get("c")!.y);
    expect(at.get("b")!.x + at.get("c")!.x).toBeCloseTo(0);
    expect(at.get("far")!.y).toBeGreaterThan(at.get("d")!.y);
  });

  it("spaces a circle so a larger graph gets a larger circle", () => {
    const small = circle(nodes.slice(0, 3), 30);
    const many = Array.from({ length: 200 }, (_, i) => node(`n${i}`));
    const large = circle(many, 30);
    const radius = (at: Map<string, { x: number; y: number }>) => Math.hypot(at.values().next().value!.x, at.values().next().value!.y);
    expect(radius(large)).toBeGreaterThan(radius(small));
  });

  it("gives every group a centre of its own, or the middle when there is one group", () => {
    const centres = clusterCentres(nodes, 40);
    expect(centres.size).toBe(3);
    const points = [...centres.values()].map((p) => `${Math.round(p.x)},${Math.round(p.y)}`);
    expect(new Set(points).size).toBe(3);
    expect(clusterCentres([node("x"), node("y")], 40).get("a")).toEqual({ x: 0, y: 0 });
  });
});
