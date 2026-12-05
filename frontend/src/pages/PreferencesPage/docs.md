# `src/pages/PreferencesPage` — PreferencesPage

Personal preferences (§40).

## Files

| File | What it is |
| --- | --- |
| `AppearanceSection.tsx` | Exports `AppearanceSection`. |
| `DefaultsSection.tsx` | Exports `DefaultsSection`. |
| `FormatsSection.tsx` | Send one field of one section, so the rest cannot be clobbered. |
| `index.tsx` | Personal preferences (§40). |
| `landing.ts` | Where the logo and the index route can be pointed. |
| `MailSection.tsx` | Exports `MailSection`. |
| `NotificationsSection.tsx` | When a notification arrives: whether it pops up, which kinds, for how long, where, and with sound. |
| `sectionProps.ts` | What every section is handed: the reader's preferences and the save that writes one part. |
| `sections.tsx` | The preference sections, in page order — one registry the side navigation and the page body are both drawn from, so a section cannot be listed in one and missing from the other. |
| `Setting.tsx` | One labelled control with the reason it exists underneath it. |
| `usePreferencesPage.ts` | The reader's preferences, the pop-up preview, and the page's commands. |

## Entry points and exports

- `index.tsx` — the folder's import: `landingPath`, `default (PreferencesPage)`
- `AppearanceSection.tsx` — `AppearanceSection`
- `DefaultsSection.tsx` — `DefaultsSection`
- `FormatsSection.tsx` — `FormatsSection`
- `landing.ts` — `LANDING_PAGES`, `landingPath`
- `MailSection.tsx` — `MailSection`
- `NotificationsSection.tsx` — `NotificationsSection`
- `sections.tsx` — `SECTIONS`
- `Setting.tsx` — `Setting`
- `usePreferencesPage.ts` — `usePreferencesPage`

## Neighbours

Uses: [`src/api`](../../api/docs.md), [`src/commands`](../../commands/docs.md), [`src/components`](../../components/docs.md), [`src/components/layout`](../../components/layout/docs.md), [`src/lib`](../../lib/docs.md), [`src/settings`](../../settings/docs.md), [`src/theme`](../../theme/docs.md).

Used by: [`src/app`](../../app/docs.md), [`src/app/routes`](../../app/routes/docs.md).

Part of [`src/pages`](../docs.md).
