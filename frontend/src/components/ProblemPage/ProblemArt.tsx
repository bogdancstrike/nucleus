/**
 * The illustration beside each problem page — flat, in the product's palette.
 *
 * One scene per kind, drawn from the same few pieces so they read as a set:
 * a soft blob in the accent's tint, the Nucleus orbit rings (the mark's own
 * two ellipses, the product's fingerprint), a ground shadow and a scatter of
 * dots. Colours come from CSS custom properties (`problems.css`), so every
 * scene follows light and dark without a second drawing. Purely decorative:
 * `aria-hidden`, and the page says everything in words.
 */
import type { ReactNode } from "react";

import type { ProblemKind } from "./problems";

function Gear({ x, y, r, spin = "cw" }: { x: number; y: number; r: number; spin?: "cw" | "ccw" }) {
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

function Cone({ x, y, s = 1 }: { x: number; y: number; s?: number }) {
  return (
    <g transform={`translate(${x} ${y}) scale(${s})`}>
      <ellipse cx="0" cy="0" rx="24" ry="6" className="pa-shadow" />
      <path d="M-18 0 L-6 -52 L6 -52 L18 0 Z" className="pa-amber" />
      <path d="M-13.5 -18 L13.5 -18 L11 -28 L-11 -28 Z M-8.5 -38 L8.5 -38 L7 -44 L-7 -44 Z" className="pa-surface" />
      <rect x="-22" y="-4" width="44" height="6" rx="2" className="pa-amber-deep" />
    </g>
  );
}

function Warning({ x, y, s = 1 }: { x: number; y: number; s?: number }) {
  return (
    <g transform={`translate(${x} ${y}) scale(${s})`}>
      <rect x="-26" y="-26" width="52" height="52" rx="8" transform="rotate(45)" className="pa-amber" />
      <rect x="-3.5" y="-16" width="7" height="20" rx="3.5" className="pa-ink" />
      <circle cy="11" r="4" className="pa-ink" />
    </g>
  );
}

/** A browser-ish window: the product's own surface, with a title bar. */
function Screen({ x, y, w, h, children }: { x: number; y: number; w: number; h: number; children?: ReactNode }) {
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

const MAINTENANCE = (
  <>
    {/* The crane holding the sign over the screen being worked on. */}
    <g className="pa-line-g">
      <path d="M392 330 V64 M412 330 V64" />
      <path d="M392 330 L412 306 L392 282 L412 258 L392 234 L412 210 L392 186 L412 162 L392 138 L412 114 L392 90 L412 64" />
      <path d="M232 58 H432 M232 72 H412" />
      <path d="M232 58 L252 72 L272 58 L292 72 L312 58 L332 72 L352 58 L372 72 L392 58" />
      <path d="M300 72 V112" className="pa-cable" />
    </g>
    <rect x="384" y="40" width="36" height="24" rx="4" className="pa-accent" />
    <g className="pa-swing"><Warning x={300} y={134} s={0.72} /></g>
    <Screen x={96} y={150} w={250} h={150}>
      <rect x="18" y="16" width="120" height="10" rx="5" className="pa-soft" />
      <rect x="18" y="34" width="86" height="8" rx="4" className="pa-soft" />
      <Gear x={86} y={88} r={20} />
      <Gear x={122} y={70} r={12} spin="ccw" />
      <rect x="160" y="56" width="70" height="44" rx="8" className="pa-soft" />
      <rect x="170" y="66" width="38" height="6" rx="3" className="pa-accent" />
      <rect x="170" y="80" width="50" height="6" rx="3" className="pa-soft-2" />
    </Screen>
    <rect x="200" y="300" width="42" height="22" className="pa-chrome" />
    <rect x="170" y="320" width="102" height="10" rx="5" className="pa-chrome" />
    {/* The barrier in front. */}
    <g transform="translate(40 300)">
      <rect x="8" y="0" width="6" height="40" className="pa-ink-soft" />
      <rect x="112" y="0" width="6" height="40" className="pa-ink-soft" />
      <rect x="0" y="0" width="126" height="18" rx="4" className="pa-amber" />
      <path d="M14 0 L4 18 M38 0 L28 18 M62 0 L52 18 M86 0 L76 18 M110 0 L100 18" className="pa-stripe" />
    </g>
    <Cone x={356} y={342} />
    <Cone x={318} y={346} s={0.7} />
  </>
);

const SERVER = (
  <>
    <Screen x={86} y={92} w={300} h={200}>
      <path d="M24 130 L70 92 L104 108 L146 58 L176 74" className="pa-chart" />
      <path d="M176 74 L198 148 L236 140 L270 160" className="pa-chart pa-chart--down" />
      <circle cx="198" cy="148" r="6" className="pa-danger" />
      <rect x="24" y="150" width="252" height="1.5" className="pa-soft-2" />
    </Screen>
    {/* The bug that did it, under a magnifier. */}
    <g transform="translate(352 262)">
      <circle r="44" className="pa-surface pa-outline" />
      <circle r="36" className="pa-soft" />
      <ellipse cy="4" rx="14" ry="18" className="pa-danger" />
      <circle cy="-16" r="8" className="pa-danger-deep" />
      <path d="M-14 -2 H-26 M14 -2 H26 M-13 10 L-24 18 M13 10 L24 18 M-12 -10 L-22 -18 M12 -10 L22 -18" className="pa-bug-legs" />
      <path d="M0 -10 V22" className="pa-bug-line" />
      <path d="M32 32 L58 58" className="pa-handle" />
    </g>
    <g className="pa-spark">
      <path d="M104 72 l8 -18 l4 12 l10 -16" />
      <path d="M380 92 l10 -6 M386 76 l12 2 M374 70 l2 -12" />
    </g>
    <Warning x={86} y={300} s={0.6} />
  </>
);

const NOT_FOUND = (
  <>
    {/* A folded map with the route that ran out. */}
    <g transform="translate(92 120)">
      <path d="M0 24 L92 0 L184 24 L276 0 V196 L184 220 L92 196 L0 220 Z" className="pa-surface pa-outline" />
      <path d="M92 0 V196 M184 24 V220" className="pa-fold" />
      <path d="M0 24 L92 0 V196 L0 220 Z" className="pa-soft" />
      <path d="M184 24 L276 0 V196 L184 220 Z" className="pa-soft" />
      <path d="M30 170 C70 150 80 110 120 120 S170 160 200 110 S240 60 250 70" className="pa-route" />
      <circle cx="30" cy="170" r="7" className="pa-accent" />
    </g>
    {/* The pin where the page should have been. */}
    <g transform="translate(342 150)">
      <g className="pa-bob">
        <path d="M0 52 C-26 22 -30 8 -30 -4 A30 30 0 0 1 30 -4 C30 8 26 22 0 52 Z" className="pa-accent" />
        <circle cy="-4" r="16" className="pa-surface" />
        <text y="3" textAnchor="middle" className="pa-q">?</text>
      </g>
    </g>
    <g transform="translate(150 334)">
      <circle r="30" className="pa-lens" />
      <path d="M22 22 L44 44" className="pa-handle" />
    </g>
  </>
);

const FORBIDDEN = (
  <>
    <path d="M240 70 L338 108 V196 C338 262 292 308 240 332 C188 308 142 262 142 196 V108 Z" className="pa-accent" />
    <path d="M240 92 L318 122 V196 C318 250 282 288 240 308 C198 288 162 250 162 196 V122 Z" className="pa-shield-in" />
    <g transform="translate(240 206)">
      <path d="M-26 -14 V-34 A26 26 0 0 1 26 -34 V-14" className="pa-shackle" />
      <rect x="-40" y="-16" width="80" height="66" rx="12" className="pa-surface" />
      <circle cy="10" r="9" className="pa-ink" />
      <rect x="-3.5" y="12" width="7" height="22" rx="3.5" className="pa-ink" />
    </g>
    {/* The key that would open it — in somebody else's hands. */}
    <g transform="translate(364 290) rotate(-30)">
      <g className="pa-bob">
        <circle r="18" className="pa-amber" />
        <circle r="7" className="pa-surface" />
        <path d="M18 -4 H70 V4 H62 V14 H54 V4 H18 Z" className="pa-amber" />
      </g>
    </g>
  </>
);

const SESSION = (
  <>
    <g transform="translate(232 196)">
      <circle r="112" className="pa-surface pa-outline" />
      <circle r="96" className="pa-soft" />
      {Array.from({ length: 12 }, (_, i) => (
        <rect key={i} x="-2.5" y="-90" width="5" height={i % 3 === 0 ? 16 : 9} rx="2.5" className="pa-tick" transform={`rotate(${i * 30})`} />
      ))}
      <rect x="-4" y="-62" width="8" height="66" rx="4" className="pa-ink" />
      <rect x="-4" y="-4" width="48" height="8" rx="4" className="pa-accent" />
      <circle r="10" className="pa-ink" />
    </g>
    {/* The hourglass that ran out. */}
    <g transform="translate(374 286)">
      <rect x="-26" y="-48" width="52" height="8" rx="4" className="pa-ink-soft" />
      <rect x="-26" y="40" width="52" height="8" rx="4" className="pa-ink-soft" />
      <path d="M-20 -40 H20 C20 -14 4 -6 4 0 C4 6 20 14 20 40 H-20 C-20 14 -4 6 -4 0 C-4 -6 -20 -14 -20 -40 Z" className="pa-glass" />
      <path d="M-14 40 C-14 26 -2 20 0 14 C2 20 14 26 14 40 Z" className="pa-amber" />
    </g>
    <text x="86" y="110" className="pa-zz">z</text>
    <text x="106" y="86" className="pa-zz pa-zz--s">z</text>
  </>
);

const SWITCHED_OFF = (
  <>
    <Screen x={100} y={110} w={280} h={190}>
      {[0, 1, 2].map((row) => (
        <g key={row} transform={`translate(24 ${26 + row * 46})`}>
          <rect width="130" height="10" rx="5" className="pa-soft" />
          <rect y="16" width="86" height="7" rx="3.5" className="pa-soft-2" />
          <rect x="186" y="-2" width="46" height="26" rx="13" className={row === 1 ? "pa-toggle-off" : "pa-accent"} />
          <circle cx={row === 1 ? 199 : 219} cy="11" r="9" className="pa-surface" />
        </g>
      ))}
    </Screen>
    <Gear x={392} y={300} r={26} />
    <Gear x={352} y={326} r={14} spin="ccw" />
  </>
);

const SCENES: Record<ProblemKind, ReactNode> = {
  switched_off: SWITCHED_OFF,
  maintenance: MAINTENANCE,
  server: SERVER,
  not_found: NOT_FOUND,
  forbidden: FORBIDDEN,
  unauthorized: FORBIDDEN,
  session_expired: SESSION,
};

export function ProblemArt({ kind }: { kind: ProblemKind }) {
  return (
    <svg className="pa" viewBox="0 0 480 400" aria-hidden="true" data-testid="problem-art" data-kind={kind}>
      <path
        className="pa-blob"
        d="M84 120 C112 48 220 22 300 46 C384 70 452 128 440 214 C428 300 360 364 262 368 C160 372 72 334 50 254 C36 202 64 170 84 120 Z"
      />
      {/* The Nucleus orbits — the mark's own two ellipses, large and faint. */}
      <g className="pa-orbits" transform="translate(240 206)">
        <ellipse rx="214" ry="84" transform="rotate(-24)" />
        <ellipse rx="214" ry="84" transform="rotate(66)" />
      </g>
      <ellipse cx="240" cy="356" rx="190" ry="12" className="pa-shadow" />
      <g className="pa-dots">
        <circle cx="62" cy="88" r="5" />
        <circle cx="430" cy="56" r="4" />
        <circle cx="452" cy="300" r="6" />
        <circle cx="36" cy="322" r="3.5" />
        <rect x="60" y="214" width="9" height="9" rx="2" />
        <rect x="432" y="160" width="8" height="8" rx="2" />
      </g>
      {SCENES[kind]}
    </svg>
  );
}
