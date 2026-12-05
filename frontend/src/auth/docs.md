# `src/auth` — Sign-in and acting as someone else

The session: the Keycloak adapter configured at run time, `AuthProvider` (who is signed in, their permissions and `can()`), and `ImpersonationProvider` for an administrator acting as another user.

## Files

| File | What it is |
| --- | --- |
| `AuthProvider.tsx` | Whether this browser has painted the app before, and so remembers a density. |
| `ImpersonationProvider.tsx` | Acting as somebody else (§12). |
| `keycloak.ts` | Runtime-configured Keycloak adapter. |

## Tests

`AuthProvider.test.tsx`, `keycloak.test.ts`, `keycloakAdapter.test.ts`.

## Entry points and exports

- `AuthProvider.tsx` — `AuthProvider`, `useAuth`, `useOptionalAuth`, `usePermission`
- `ImpersonationProvider.tsx` — `ImpersonationProvider`, `useImpersonation`
- `keycloak.ts` — `initializeAuth`, `SESSION_EXPIRED_PATH`, `markSignedIn`, `recordSignInAttempt`, `resetSignInGuard`, `signInAgain`, `signOut`

## Neighbours

Uses: [`src`](../docs.md), [`src/api`](../api/docs.md), [`src/lib`](../lib/docs.md), [`src/theme`](../theme/docs.md).

Used by: [`src`](../docs.md), [`src/app`](../app/docs.md), [`src/app/routes`](../app/routes/docs.md), [`src/app/shell`](../app/shell/docs.md), [`src/components/CommandPalette`](../components/CommandPalette/docs.md), [`src/components/announcements`](../components/announcements/docs.md), [`src/components/assistant`](../components/assistant/docs.md), [`src/components/collab/ConversationView`](../components/collab/ConversationView/docs.md), [`src/components/comments`](../components/comments/docs.md), [`src/components/decisions`](../components/decisions/docs.md), [`src/components/explorer/SavedSearchForm`](../components/explorer/SavedSearchForm/docs.md), [`src/components/onboarding`](../components/onboarding/docs.md), [`src/components/records`](../components/records/docs.md), [`src/framework/access`](../framework/access/docs.md), and 16 more.

Part of [`src`](../docs.md).
