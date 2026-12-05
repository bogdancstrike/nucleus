# `src/styles/decisions` — decisions.css parts

The parts of `src/styles/decisions.css` (time, approvals, SLA, the forms designer and the public form), split by section so no sheet passes 300 lines. `decisions.css` imports them in this order, and Vite inlines them, so the cascade is the one the single sheet had and every component still imports `decisions.css`.

## Files

| File | What it is |
| --- | --- |
| `public-form.css` | The public form: the sign-in page's glass. |
| `shared-pieces.css` | Shared pieces. |
