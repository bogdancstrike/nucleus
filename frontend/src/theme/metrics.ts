/** Shape and size: radii, fonts, densities, layout widths and shadows. */

export const RADIUS = { control: 12, card: 28, modal: 30, pill: 999 } as const;

export const FONT = {
  family:
    "'Inter Variable', Inter, -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, 'Helvetica Neue', Arial, sans-serif",
  mono: "'JetBrains Mono', ui-monospace, SFMono-Regular, Menlo, Consolas, monospace",
  sizes: { xs: 12, sm: 13, base: 14, md: 16, lg: 20, xl: 24, xxl: 30 },
} as const;

export type Density = "compact" | "middle" | "comfortable";

/**
 * The three density modes (§1, §40).
 *
 * `compact` fits about forty rows on a laptop screen, which is the point: an
 * operator scanning a queue wants the whole queue, not eight rows and a lot of
 * air.
 */
export const DENSITY: Record<
  Density,
  { rowHeight: number; controlHeight: number; fontSize: number; padding: number }
> = {
  compact: { rowHeight: 44, controlHeight: 36, fontSize: 14, padding: 12 },
  middle: { rowHeight: 52, controlHeight: 40, fontSize: 14, padding: 14 },
  comfortable: { rowHeight: 56, controlHeight: 44, fontSize: 14, padding: 16 },
};

/**
 * How much the whole interface is scaled at each density — text *and*
 * components together, so "relaxed" is the same page read from further away
 * rather than the same text in bigger boxes. Applied as CSS `zoom` on the
 * document, which scales portals (menus, modals) along with the page.
 */
export const DENSITY_ZOOM: Record<Density, number> = { compact: 0.9, middle: 1, comfortable: 1.12 };

/** What each density is called where a reader chooses it. */
export const DENSITY_LABEL: Record<Density, string> = {
  compact: "Compact",
  middle: "Normal",
  comfortable: "Relaxed",
};

export const LAYOUT = {
  headerHeight: 56,
  sidebarWidth: 240,
  sidebarCollapsedWidth: 64,
  contentMaxWidth: 1680,
  breakpoints: { mobile: 768, tablet: 1024, laptop: 1440 },
} as const;

export const SHADOW = {
  sm: "0 2px 12px rgba(40, 35, 60, 0.08)",
  md: "0 14px 36px rgba(40, 35, 60, 0.11)",
  lg: "0 24px 60px rgba(40, 35, 60, 0.16)",
  xl: "0 30px 80px rgba(35, 26, 36, 0.24)",
} as const;

/**
 * Shadows for dark mode.
 *
 * A translucent-navy shadow over a charcoal surface is invisible; depth in a
 * dark UI comes from a *darker* shadow, not a lighter one, so these are much
 * more opaque than their light counterparts.
 */
export const SHADOW_DARK = {
  sm: "0 1px 2px rgba(0, 0, 0, 0.5)",
  md: "0 4px 16px rgba(0, 0, 0, 0.5)",
  lg: "0 12px 34px rgba(0, 0, 0, 0.62)",
  xl: "0 20px 56px rgba(0, 0, 0, 0.7)",
} as const;
