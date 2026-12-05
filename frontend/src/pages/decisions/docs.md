# `src/pages/decisions` — Time and decisions pages

Approvals, SLA policies, time tracking and intake forms: the form list and designer here, the public form page and its entry, and one folder per larger page.

## Files

| File | What it is |
| --- | --- |
| `FormDesignerPage.tsx` | The form designer: drag fields in from the palette, drag them into order, map each onto a field of the record it creates, set who can answer and what they are told — and read what came in. |
| `FormsPage.tsx` | Intake forms: what each one creates, who can answer it, and how it is doing. |
| `publicEntry.tsx` | `/f/<slug>`, outside the signed-in application. |
| `PublicFormPage.tsx` | A published intake form, outside the application — the sign-in page's glass, no sidebar, no account needed for a PUBLIC one. |

## Folders

- [`src/pages/decisions/ApprovalsPage`](ApprovalsPage/docs.md) — ApprovalsPage
- [`src/pages/decisions/SlaPoliciesPage`](SlaPoliciesPage/docs.md) — SlaPoliciesPage
- [`src/pages/decisions/TimePage`](TimePage/docs.md) — TimePage
- [`src/pages/decisions/formDesigner`](formDesigner/docs.md) — The form designer's parts

## Tests

`ApprovalsPage.test.tsx`, `Forms.test.tsx`, `SlaPoliciesPage.test.tsx`, `TimePage.test.tsx`.

## Entry points and exports

- `FormDesignerPage.tsx` — `moved`, `newField`, `default (FormDesignerPage)`
- `FormsPage.tsx` — `FORM_STATUS_TONE`, `default (FormsPage)`
- `publicEntry.tsx` — `publicFormSlug`, `mountPublicForm`
- `PublicFormPage.tsx` — `PublicFormPage`

## Neighbours

Uses: [`src/api`](../../api/docs.md), [`src/app`](../../app/docs.md), [`src/auth`](../../auth/docs.md), [`src/commands`](../../commands/docs.md), [`src/components`](../../components/docs.md), [`src/components/decisions`](../../components/decisions/docs.md), [`src/components/icons`](../../components/icons/docs.md), [`src/lib`](../../lib/docs.md), [`src/styles`](../../styles/docs.md), [`src/theme`](../../theme/docs.md).

Used by: [`src`](../../docs.md), [`src/app/routes`](../../app/routes/docs.md).

Part of [`src/pages`](../docs.md).
