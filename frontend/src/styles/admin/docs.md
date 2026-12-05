# `src/styles/admin` — admin.css parts

The parts of `src/styles/admin.css` (the admin page frame, the search bar, tables, tiles, grants, modals and phone layouts), split by section so no sheet passes 300 lines. `admin.css` imports them in this order, and Vite inlines them, so the cascade is the one the single sheet had and every component still imports `admin.css`.

## Files

| File | What it is |
| --- | --- |
| `demo-only-helpers.css` | Demo-only helpers. |
| `modals.css` | Modals on these pages (new role, …) |
| `page.css` | The page. |
