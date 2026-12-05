# `src/pages/showcase/docs` — Showcase documentation data

What the showcase documents and how: the component and framework registries, the starter-template registry, the demo and template sources read as text, the demo frame and the code highlighter.

## Files

| File | What it is |
| --- | --- |
| `CodeBlock.tsx` | Code, highlighted, with one-click copy (§60) |
| `DemoFrame.tsx` | One live demo, with its code a toggle away (§60) |
| `frameworkRegistry.ts` | The page framework's entries in the component documentation (§framework) |
| `highlight.tsx` | A very small TSX highlighter (§60) |
| `registry.ts` | What the component documentation documents, and in what order (§60) |
| `sources.ts` | The demos and their source, from the same files (§60) |
| `templateRegistry.ts` | The starter page templates (§61) — each a file in `./templates`, rendered live as its own thumbnail and shown as its own code, so the picture, the skeleton and the copy are one thing |

## Folders

- [`src/pages/showcase/docs/demos`](demos/docs.md) — Component demos
- [`src/pages/showcase/docs/entries`](entries/docs.md) — Component documentation entries
- [`src/pages/showcase/docs/templates`](templates/docs.md) — Starter page templates

## Tests

`demos.test.tsx`, `registry.test.ts`, `starters.test.tsx`.

## Entry points and exports

- `CodeBlock.tsx` — `copyText`, `CopyButton`, `CodeBlock`
- `DemoFrame.tsx` — `Stage`, `DemoFrame`
- `frameworkRegistry.ts` — `FRAMEWORK_ENTRIES`
- `highlight.tsx` — `tokenize`, `highlight`
- `registry.ts` — `GROUPS`, `ENTRIES`, `DOCUMENTED_COMPONENTS`, `searchText`
- `sources.ts` — `DEMOS`, `DEMO_SOURCE`, `TEMPLATES`, `TEMPLATE_SOURCE`
- `templateRegistry.ts` — `STARTER_GROUPS`, `STARTERS`, `starterOf`

## Neighbours

Uses: [`src/theme`](../../../theme/docs.md), [`src/theme/antd`](../../../theme/antd/docs.md).

Used by: [`src/pages/showcase/ComponentsPage`](../ComponentsPage/docs.md), [`src/pages/showcase/TemplatesPage`](../TemplatesPage/docs.md).

Part of [`src/pages/showcase`](../docs.md).
