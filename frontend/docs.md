# `frontend/` — the Nucleus single-page application

React 18 + TypeScript, built with Vite, styled with AntD 5 under the glass skin, data through TanStack Query, charts in ECharts. The browser talks only to the backend API under `/platform/` (proxied by Vite in development, by nginx in the image) and to the live WebSocket channel.

## Files

| File | What it is |
| --- | --- |
| `package.json` | Dependencies and the scripts: `dev`, `build` (`tsc --noEmit && vite build`), `typecheck`, `lint` (`eslint src e2e`), `test`, `test:coverage`, `test:e2e`. |
| `vite.config.ts` | The dev server (API and WebSocket proxied, so the browser never goes cross-origin), the `@` → `src` alias, chunking, and the Vitest settings (jsdom, `src/test/setup.ts`). |
| `vitest.coverage.config.ts` | The coverage run; it fails below 95 % of lines. |
| `tsconfig.json` | Strict TypeScript over `src`, `e2e` and the config files. |
| `eslint.config.js` | Type-aware lint: no floating promises, no `any`, hooks rules, and size limits — 200 code lines per source module, 400 per test file, 80 per function, complexity 15. |
| `eslint.oversized.json` | Files allowed past the size limit, with none listed: the list is kept empty. |
| `playwright.config.ts` | The end-to-end run: a `setup` project signs every persona in once, `chromium` runs the specs as the admin by default, and `last` runs the `*.last.spec.ts` files that change a shared persona after everything else. |
| `index.html` | The page Vite serves; `src/main.tsx` mounts into `#root`. |
| `Dockerfile`, `nginx.conf`, `.dockerignore` | The image: `npm ci` and `npm run build` in node, then the static bundle served by nginx, which proxies `/platform/` (the API and the live WebSocket) and `/swagger.json` to the upstream in `NUCLEUS_API_UPSTREAM`. |

## Folders

- [`src/`](src/docs.md) — the application: API layer, shell, components, pages, framework, theme and the unit-test harness. Every folder under it has its own `docs.md` (enforced by `src/test/docs.test.ts`).
- `e2e/` — Playwright specs, one per area, with `auth.setup.ts` writing a signed-in state per persona into `.auth/`, `api.ts` for setup through the API, `audit/` and `audit-b/` for the layout and console sweeps, and `fixtures/` for upload files.
- `public/` — files copied as-is into the bundle (the favicon).
- `scripts/` — one-off maintenance: `vendor-world-map.py` regenerates `src/assets/world-110m.geo.json`.
- Generated and ignored: `dist/` (build), `coverage/`, `test-results/`, `playwright-report/`, `.auth/`.

## Entry points

- `npm run dev` — Vite on :5174, proxying `/platform` to the backend on :5101.
- `src/main.tsx` → `src/App.tsx` — providers, then every route inside the shell.
- `npm test` / `npm run test:coverage` — Vitest over `src/**/*.test.ts(x)`; `npm run test:e2e` — Playwright against a running stack.

## Neighbours

The backend (`../backend`) serves the API this app calls; its contracts are typed in `src/api/`. The compose file at the repository root builds this folder's image as the `frontend` service. Product and architecture notes live in `../docs/` (`docs/architecture/frontend.md`, `docs/TODO.md`).
