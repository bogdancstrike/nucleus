# `src` — The application source

The React single-page application: `main.tsx` mounts it, `App.tsx` routes every page inside the shell, and the folders below hold the API layer, the shell, the shared components, the pages, the page framework, the design tokens and the test harness.

## Files

| File | What it is |
| --- | --- |
| `App.tsx` | The application: every page inside the shell. |
| `config.ts` | Build-time constants. |
| `main.tsx` | The entry point: mounts `App` with its providers into `#root`. |
| `vite-env.d.ts` | Type declarations for the build. |

## Folders

- [`src/api`](api/docs.md) — The typed API layer
- [`src/app`](app/docs.md) — The application shell and its wiring
- [`src/assets`](assets/docs.md) — Static assets bundled with the app
- [`src/auth`](auth/docs.md) — Sign-in and acting as someone else
- [`src/commands`](commands/docs.md) — Page commands for the palette
- [`src/components`](components/docs.md) — Shared components
- [`src/entities`](entities/docs.md) — Entity pages' shared layer
- [`src/framework`](framework/docs.md) — framework
- [`src/hooks`](hooks/docs.md) — Shared hooks
- [`src/lib`](lib/docs.md) — Shared logic
- [`src/live`](live/docs.md) — The live channel
- [`src/pages`](pages/docs.md) — Pages
- [`src/public`](public/docs.md) — Public pages
- [`src/settings`](settings/docs.md) — Reader settings and feature flags
- [`src/styles`](styles/docs.md) — Stylesheets
- [`src/test`](test/docs.md) — The test harness
- [`src/theme`](theme/docs.md) — Design tokens and theme

## Entry points and exports

- `App.tsx` — `default (App)`
- `config.ts` — `API_PREFIX`, `CORRELATION_HEADER`, `STORAGE_KEYS`
