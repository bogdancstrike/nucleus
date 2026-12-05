/**
 * What the hands do: left click picks, double click opens, right click (or
 * the menu key, or Shift+F10) asks for the menu, hovering lights a node's
 * neighbours, and dragging moves a node — and pins it there when the reader
 * has asked for that.
 */
import { drag as d3drag, type D3DragEvent } from "d3-drag";
import type { Simulation } from "d3-force";
import type { Selection } from "d3-selection";

import { neighbours } from "./layouts";
import type { GraphSettings, Link, MenuPoint, Placed } from "./types";

interface Handlers {
  onSelect?: (key: string | null) => void;
  onOpen?: (key: string) => void;
  onMenu?: (key: string | null, point: MenuPoint) => void;
}

export function interact(
  svg: SVGSVGElement,
  root: Selection<SVGSVGElement, unknown, null, undefined>,
  group: Selection<SVGGElement, Placed, SVGGElement, unknown>,
  links: Link[],
  engine: Simulation<Placed, Link>,
  settings: GraphSettings,
  { onSelect, onOpen, onMenu }: Handlers,
): void {
  // Menus are placed relative to the graph's own box, which is what the page positions them in.
  const at = (clientX: number, clientY: number): MenuPoint => {
    const box = svg.getBoundingClientRect();
    return { x: clientX - box.left, y: clientY - box.top };
  };
  const near = neighbours(links.map((link) => ({ source: (link.source as Placed).key, target: (link.target as Placed).key })));

  group
    .on("click", (event: MouseEvent, node) => {
      event.stopPropagation();
      onSelect?.(node.key);
    })
    .on("dblclick", (event: MouseEvent, node) => {
      event.stopPropagation();
      if (node.openable) onOpen?.(node.key);
    })
    .on("contextmenu", (event: MouseEvent, node) => {
      event.preventDefault();
      event.stopPropagation();
      onSelect?.(node.key);
      onMenu?.(node.key, at(event.clientX, event.clientY));
    })
    .on("keydown", (event: KeyboardEvent, node) => {
      if (event.key === "Enter" || event.key === " ") {
        event.preventDefault();
        onSelect?.(node.key);
      } else if (event.key === "ContextMenu" || (event.key === "F10" && event.shiftKey)) {
        event.preventDefault();
        const box = (event.currentTarget as Element).getBoundingClientRect();
        onSelect?.(node.key);
        onMenu?.(node.key, at(box.right, box.bottom));
      }
    });

  if (settings.hoverFocus) {
    group
      .on("pointerenter", (_event, node) => {
        const lit = near.get(node.key) ?? new Set<string>();
        root.classed("is-hovering", true);
        group.classed("is-near", (other) => other.key === node.key || lit.has(other.key));
        root
          .selectAll<SVGLineElement, Link>("line")
          .classed("is-near", (link) => (link.source as Placed).key === node.key || (link.target as Placed).key === node.key);
      })
      .on("pointerleave", () => {
        root.classed("is-hovering", false);
        group.classed("is-near", false);
        root.selectAll("line").classed("is-near", false);
      });
  }

  root.on("click", (event: MouseEvent) => {
    if (event.target === svg) onSelect?.(null);
  });
  root.on("contextmenu", (event: MouseEvent) => {
    event.preventDefault();
    onMenu?.(null, at(event.clientX, event.clientY));
  });

  type Dragging = D3DragEvent<SVGGElement, Placed, Placed>;
  group.call(
    d3drag<SVGGElement, Placed>()
      // Only the main button drags; the right one is the menu.
      .filter((event: MouseEvent) => !event.button)
      .on("start", (event: Dragging, node) => {
        if (!event.active) engine.alphaTarget(0.15).restart();
        node.fx = node.x;
        node.fy = node.y;
      })
      .on("drag", (event: Dragging, node) => {
        node.fx = event.x;
        node.fy = event.y;
      })
      .on("end", (event: Dragging, node) => {
        if (!event.active) engine.alphaTarget(0);
        if (!settings.pinOnDrag) {
          node.fx = null;
          node.fy = null;
        }
      }),
  );
}
