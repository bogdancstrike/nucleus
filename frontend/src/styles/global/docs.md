# `src/styles/global` — The global stylesheet

The foundation (page ground, focus ring, scrollbars) and the product-wide rules split by area, read from the custom properties `AppearanceProvider` writes.

## Files

| File | What it is |
| --- | --- |
| `admin-lists.css` | Scrolls inside itself: fifty request lines must not set the drawer's height. |
| `announcements-and-records.css` | ── The announcement band (§17) ────────────────────────────────────────── A band rather than a toast, for the reason the impersonation one is: a toast is gone in four seconds and a maintenance window is not. |
| `board-cards.css` | A card. |
| `calendar.css` | The month. |
| `cards-and-tags.css` | ── KPI tiles ──────────────────────────────────────────────────────── |
| `dashboard-widgets.css` | A dashboard widget's number. |
| `documents-and-health.css` | One block on the page. |
| `files-and-boards.css` | A preset-coloured tag's text (§55). |
| `foundation.css` | The global stylesheet. |
| `home-and-settings.css` | The band a person lands on. |
| `logs-jobs-orgs.css` | "and worse" is the whole behaviour of the level chips, so it is on them. |
| `mail-and-home.css` | Three panes: folders, conversations, the one being read. |
| `notifications-and-matrix.css` | ── The notification centre (§17) ─────────────────────────────────────── A feed, not a table. |
| `palette-and-bell.css` | ── the command palette (⌘K, §31) ───────────────────────────────────── One definition, light and dark. |
| `problems-and-explorer.css` | ── problem pages (§34) ────────────────────────────────────────────── |
| `quiet-nav.css` | A quiet navigation, where a button used to be (§60). |
| `record-views.css` | A list beside what the list is about — tickets' triage queue (§63), reports, files. |
| `reports-and-automations.css` | The analysis question as one bar (§28, §44). |
| `search-and-relations.css` | Every result mode keeps its preview action at the trailing edge, so the eye finds it in the same place whichever mode the reader chose. |
| `showcase.css` | ── Showcase (§60, §61) ───────────────────────────────────────────────── Documentation pages, so the layout gives the *explanation* as much room as the thing being explained: a component demonstrated without saying… |
| `widgets-and-lists.css` | The calendar agenda. |
