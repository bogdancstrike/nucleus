# `src/styles/insights` — insights.css parts

The parts of `src/styles/insights.css` (the ask box, an insight's page, the registry's grid, the gallery and the map node; prefix `nx-in-`), split by section so no sheet passes 300 lines. `insights.css` imports them in this order, and Vite inlines them, so the cascade is the one the single sheet had and every component still imports `insights.css`.

## Files

| File | What it is |
| --- | --- |
| `asking.css` | Asking. |
| `gallery.css` | The gallery. |
| `registry-grid.css` | The registry's layout: a 12-column grid, widths as thirds and halves. |
