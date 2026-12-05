# `src/styles/knowledge` — knowledge.css parts

The parts of `src/styles/knowledge.css` (the collection list, documents, asking, the cited page and the upload tray; prefix `nx-kn-`), split by section so no sheet passes 300 lines. `knowledge.css` imports them in this order, and Vite inlines them, so the cascade is the one the single sheet had and every component still imports `knowledge.css`.

## Files

| File | What it is |
| --- | --- |
| `asking.css` | Asking. |
| `cited-page.css` | The cited page. |
| `collection-list.css` | The collection list. |
| `library.css` | The library overview, the collection page's way back, status filter, move dialog, scope picker and source cards. |
