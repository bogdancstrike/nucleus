/** The colours: neutrals, ink, paper, the logo, the accent, the semantic tones and the chart series. */

/**
 * The design tokens. One source, three consumers.
 *
 * The AntD theme, the CSS custom properties and the ECharts theme are all
 * derived from this file. That is the whole point: a platform where the table
 * is themed by one system and the chart beside it by another is a platform
 * where the two drift, and the drift is always visible precisely where a
 * reader is comparing them.
 *
 * Rules this encodes:
 *
 * - **Colour means something.** Status, severity and health get colour;
 *   nothing else does. There is one accent, and it is the logo's core.
 * - **Density is a first-class axis.** Enterprise users compare rows. The
 *   compact scale is not an afterthought bolted on for mobile.
 * - **Status colours are fixed per vocabulary**, so one status is one colour on
 *   the board, in the table and in the chart.
 */

export const NEUTRAL = {
  50: "#f6f7f9",
  100: "#eef0f3",
  200: "#e4e6eb",
  300: "#cdd1d8",
  400: "#9aa0ab",
  // The design's `muted` ink — 5.6:1 on the page ground and on glass.
  500: "#5c6370",
  600: "#3f4552",
  700: "#2c313b",
  800: "#262a33",
  900: "#1b1e26",
  950: "#0f1116",
} as const;

/**
 * The dark ramp — near-neutral charcoal, deliberately not slate inverted.
 *
 * Slate carries a blue cast that is invisible at 95% lightness and unmissable
 * at 8%: a "dark" surface built from `NEUTRAL[900]` reads as navy, and the
 * whole product looks like it has a blue theme nobody asked for. These greys
 * are almost achromatic, so what the eye notices in dark mode is the accent
 * and the status colours — which is the only thing that should carry hue.
 *
 * Numbered by darkness like the light ramp, so `INK[800]` and `NEUTRAL[100]`
 * play the same structural role in their respective modes.
 */
export const INK = {
  950: "#0a070c",
  900: "#120e14",
  850: "#17121a",
  800: "#1e1822",
  750: "#241d29",
  700: "#2c2331",
  650: "#322839",
  600: "#3a2e3e",
  500: "#5a4c5f",
  400: "#a398a8",
  300: "#b9afbe",
  200: "#d6ccd9",
  100: "#f3e7d2",
} as const;

/**
 * The light surface. The one ground that is not a step of a ramp.
 *
 * Named so that "white" is a token like everything else: a `#ffffff` typed
 * into a component is indistinguishable from a `#ffffff` that means "the card
 * behind this", and only one of them should survive a change of theme.
 */
export const PAPER = "#ffffff";

/**
 * The logo's own three colours, and the one thing in the product that does
 * *not* follow the palette.
 *
 * A brand mark that changes hue with the theme is not a brand mark. The middle
 * value is the accent because the accent was taken *from* the logo — that is
 * the direction of the dependency, and writing it here keeps somebody from
 * "fixing" the mark when they retune the accent.
 */
export const LOGO = {
  ring: "#2457d6",
  core: "#2457d6",
  spark: "#2457d6",
} as const;

export const ACCENT = {
  50: "#eef3fd",
  100: "#dce5fa",
  200: "#b9ccf4",
  300: "#8eadec",
  400: "#5a86e2",
  500: "#2457d6",
  600: "#1e4bb8",
  700: "#1a3f9a",
  800: "#15337c",
  900: "#10275e",
} as const;

export const SEMANTIC = {
  success: "#3e9b66",
  warning: "#d99a2b",
  danger: "#cc4136",
  info: "#2b8bb3",
  neutral: NEUTRAL[500],
} as const;

/**
 * The same four meanings, at a lightness that can be *read*.
 *
 * `SEMANTIC` is tuned for fills — a bar, a dot, a lane rule — where the bar to
 * clear is 3:1 against the surface. Small text has to clear 4.5:1, and the
 * fills do not: amber `#ca8a04` on white is 2.9:1, and green `#16a34a` is
 * 3.3:1. A page that colours a sentence with them has written a sentence a
 * third of its readers cannot read.
 *
 * So the two are separated rather than compromised. Nothing gets a worse fill
 * to make a caption legible, and nothing gets an illegible caption to match a
 * bar. Both carry the same *meaning*, which is what has to agree.
 */
/**
 * The ground an initials avatar is drawn on, in both appearances.
 *
 * AntD's default is `#bfbfbf`, which carries white text at 1.84:1 — so every
 * avatar in the product without a photograph was illegible, and axe found it
 * only on the first page that draws a column of them. One value for both
 * appearances on purpose: an avatar is an identity marker and should not
 * change colour when somebody switches theme.
 */
export const AVATAR_GROUND = "#2457d6";

export const SEMANTIC_INK = {
  light: {
    // A step darker than the ink used on white, because these also land on
    // AntD's *tinted* backgrounds — a warning tag is amber on `#fffbe6`, and
    // `#a16207` there is 4.73:1 while the amber it derives is 2.82:1. One
    // value that clears the bar on both grounds beats two that each clear one.
    //
    // How dark a step depends on the tint, and the tints are *derived from
    // `SEMANTIC`* rather than AntD's stock seeds: our success and info greens
    // are saturated enough that the ramp desaturates their tints to `#d3e3d6`
    // and `#daf1f2` instead of the near-white `#f6ffed` and `#e6f4ff`. So
    // these two carry a further step. The worst ground each value has to
    // survive, and what it scores there:
    //
    //   success  #166534 on #d3e3d6  5.34:1   (#15803d was 3.76:1 — failed)
    //   warning  #854d0e on #fffbe6  6.59:1
    //   danger   #b91c1c on #fff2f0  5.92:1
    //   info     #155e75 on #daf1f2  6.18:1   (#0e7490 was 4.55:1 — passed
    //                                          by 0.05, which a hover ground
    //                                          or a nested tint undoes)
    //
    // Small text at 10px — a tag under compact density — is held to 4.5:1,
    // and none of these is ever the *only* carrier of its meaning (§64).
    success: "#1f6b40",
    warning: "#8a5208",
    danger: "#b42318",
    info: "#155e75",
  },
  dark: {
    success: "#abd7bc",
    warning: "#f0c698",
    danger: "#f5a5a0",
    info: "#9fd8e6",
  },
} as const;

/**
 * The categorical series palette for charts.
 *
 * Ordered so that adjacent series are distinguishable by hue *and* by
 * lightness — a chart read in greyscale, or by a reader with deuteranopia,
 * still separates the first four series, which is as many as most charts have.
 */
export const SERIES = [
  "#2457d6",
  "#0891b2",
  "#16a34a",
  "#ca8a04",
  "#db2777",
  "#7c3aed",
  "#0d9488",
  "#ea580c",
  "#64748b",
  "#4338ca",
] as const;
