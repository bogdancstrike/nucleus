# `src/styles/overview` — overview.css parts

The parts of `src/styles/overview.css` (the home, feed, notifications, announcements, KPI tiles, chart cards and dashboards), split by section so no sheet passes 300 lines. `overview.css` imports them in this order, and Vite inlines them, so the cascade is the one the single sheet had and every component still imports `overview.css`.

## Files

| File | What it is |
| --- | --- |
| `day-groups.css` | Day groups: small-caps label on the ground, then a glass panel of rows. |
| `notification-bell-panel.css` | Notification bell panel. |
| `organisation-dashboard.css` | Organisation dashboard: packed grids (no holes, no lone tiles) |
| `shared-overview-furniture.css` | Shared overview furniture. |
