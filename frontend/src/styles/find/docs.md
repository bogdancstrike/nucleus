# `src/styles/find` — find.css parts

The parts of `src/styles/find.css` (search, the rule builder and its drawer, results, profile and settings tabs), split by section so no sheet passes 300 lines. `find.css` imports them in this order, and Vite inlines them, so the cascade is the one the single sheet had and every component still imports `find.css`.

## Files

| File | What it is |
| --- | --- |
| `field-wells.css` | Field wells: white, a visible border, full-contrast 14px text. |
| `settings-pages.css` | Settings pages (preferences, security) — a rail and one column of cards. |
| `shared-atoms.css` | Shared atoms. |
