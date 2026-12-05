/** The pieces the problem illustrations are drawn from (see `ProblemArt`). */
import type { ReactNode } from "react";

export function Gear({ x, y, r, spin = "cw" }: { x: number; y: number; r: number; spin?: "cw" | "ccw" }) {
  return (
    <g transform={`translate(${x} ${y})`}>
      <g className={`pa-spin pa-spin--${spin}`}>
        <circle r={r} className="pa-gear-teeth" strokeWidth={r * 0.42} strokeDasharray={`${r * 0.42} ${r * 0.36}`} />
        <circle r={r * 0.82} className="pa-gear" />
        <circle r={r * 0.32} className="pa-surface" />
      </g>
    </g>
  );
}

export function Cone({ x, y, s = 1 }: { x: number; y: number; s?: number }) {
  return (
    <g transform={`translate(${x} ${y}) scale(${s})`}>
      <ellipse cx="0" cy="0" rx="24" ry="6" className="pa-shadow" />
      <path d="M-18 0 L-6 -52 L6 -52 L18 0 Z" className="pa-amber" />
      <path d="M-13.5 -18 L13.5 -18 L11 -28 L-11 -28 Z M-8.5 -38 L8.5 -38 L7 -44 L-7 -44 Z" className="pa-surface" />
      <rect x="-22" y="-4" width="44" height="6" rx="2" className="pa-amber-deep" />
    </g>
  );
}

export function Warning({ x, y, s = 1 }: { x: number; y: number; s?: number }) {
  return (
    <g transform={`translate(${x} ${y}) scale(${s})`}>
      <rect x="-26" y="-26" width="52" height="52" rx="8" transform="rotate(45)" className="pa-amber" />
      <rect x="-3.5" y="-16" width="7" height="20" rx="3.5" className="pa-ink" />
      <circle cy="11" r="4" className="pa-ink" />
    </g>
  );
}

/** A browser-ish window: the product's own surface, with a title bar. */
export function Screen({ x, y, w, h, children }: { x: number; y: number; w: number; h: number; children?: ReactNode }) {
  return (
    <g transform={`translate(${x} ${y})`}>
      <rect width={w} height={h} rx="14" className="pa-surface pa-outline" />
      <rect width={w} height="24" rx="14" className="pa-chrome" />
      <rect y="12" width={w} height="12" className="pa-chrome" />
      <circle cx="16" cy="12" r="3.5" className="pa-dot-a" />
      <circle cx="28" cy="12" r="3.5" className="pa-dot-b" />
      <circle cx="40" cy="12" r="3.5" className="pa-dot-c" />
      <g transform="translate(0 24)">{children}</g>
    </g>
  );
}
