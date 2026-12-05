/**
 * The simulation behind each view.
 *
 * Every view runs one, even the placed ones: there it pulls each node towards
 * its place instead of letting the forces decide, which is what makes a change
 * of view a movement the reader can follow rather than a cut to a new picture.
 * A pinned node (`fx`/`fy`) stays where it was put, whatever the view.
 */
import {
  forceCollide,
  forceLink,
  forceManyBody,
  forceSimulation,
  forceX,
  forceY,
  type Simulation,
} from "d3-force";

import { circle, clusterCentres, hierarchy, hops, ordered, radial, type Point } from "./layouts";
import type { GraphOrder, GraphView, Link, Placed } from "./types";

const LINK_DISTANCE = 46;

export interface Arrangement {
  view: GraphView;
  order: GraphOrder;
  spacing: number;
  degree: Map<string, number>;
  /** A rebuild over positions that are already right: start cool, barely move. */
  warm: boolean;
}

/** Where the placed views want each node, or `null` for the views the forces decide. */
export function targets(placed: Placed[], links: Link[], arrangement: Arrangement): Map<string, Point> | null {
  const { view, order, spacing, degree } = arrangement;
  const largest = Math.max(8, ...placed.map((node) => node.size));
  const gap = (largest * 2 + 18) * spacing;
  const sorted = ordered(placed, order, degree);
  if (view === "circle") return circle(sorted, gap);
  if (view !== "radial" && view !== "hierarchy") return null;
  const plain = links.map((link) => ({ source: (link.source as Placed).key, target: (link.target as Placed).key }));
  const depth = hops(placed, plain, degree);
  return view === "radial" ? radial(sorted, depth, gap) : hierarchy(sorted, depth, gap);
}

export function simulate(placed: Placed[], links: Link[], arrangement: Arrangement, charge: number): Simulation<Placed, Link> {
  const { view, spacing, warm } = arrangement;
  const engine = forceSimulation<Placed, Link>(placed)
    .alpha(warm ? 0.25 : 1)
    .force("collide", forceCollide<Placed>((node) => node.size + 5 * spacing));
  const goal = targets(placed, links, arrangement);

  if (goal) {
    // Placed: a strong pull to each node's place, nothing else.
    engine
      .force("x", forceX<Placed>((node) => goal.get(node.key)?.x ?? 0).strength(0.35))
      .force("y", forceY<Placed>((node) => goal.get(node.key)?.y ?? 0).strength(0.35))
      .alphaDecay(0.06);
    return engine;
  }

  engine
    .force("link", forceLink<Placed, Link>(links).id((node) => node.key).distance(LINK_DISTANCE * spacing).strength(view === "clusters" ? 0.06 : 0.35))
    .force("charge", forceManyBody<Placed>().strength(charge * spacing).distanceMax(520 * spacing));

  if (view === "clusters") {
    const centres = clusterCentres(placed, LINK_DISTANCE * spacing);
    const at = (node: Placed) => centres.get(node.group ?? "") ?? { x: 0, y: 0 };
    engine.force("x", forceX<Placed>((node) => at(node).x).strength(0.22)).force("y", forceY<Placed>((node) => at(node).y).strength(0.22));
  } else {
    // A gentle pull to the middle, or a detached cluster drifts off and has to be hunted for.
    engine.force("x", forceX<Placed>(0).strength(0.04)).force("y", forceY<Placed>(0).strength(0.04));
  }
  return engine;
}
