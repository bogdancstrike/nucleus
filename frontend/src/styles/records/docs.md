# `src/styles/records` — records.css parts

The parts of `src/styles/records.css` (record lists, boards, cards, record pages and forms, customers and calendars), split by section so no sheet passes 300 lines. `records.css` imports them in this order, and Vite inlines them, so the cascade is the one the single sheet had and every component still imports `records.css`.

## Files

| File | What it is |
| --- | --- |
| `customers.css` | Customers: account cards beside the book of business. |
| `record-form.css` | Record form: a centred glass sheet, two columns. |
| `status-pill.css` | Status pill: a tint of the meaning, its ink, and a dot. |
