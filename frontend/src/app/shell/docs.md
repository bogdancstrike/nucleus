# `src/app/shell` — The shell's parts

The pieces `AppShell` is assembled from, one per region and layout: the PC sidebar and its icon rail, the tablet rail, the phone tab bar and title, the header controls, the user menu, and the hooks that decide the layout, the folded state and which navigation this reader may use.

## Files

| File | What it is |
| --- | --- |
| `HeaderControls.tsx` | Breadcrumbs from the navigation itself; the last one is the current page. |
| `ImpersonationBar.tsx` | Says, on every page, whose account an administrator is acting as. |
| `NavList.tsx` | The sidebar's grouped navigation; groups fold, and the rail shows icons only. |
| `PhoneNav.tsx` | The bottom tab bar on a phone (design "Nucleus app shell", phone). |
| `ShellContent.tsx` | The page, or why the reader cannot have it. |
| `ShellHeader.tsx` | The phone's one-line title. |
| `Sidebar.tsx` | The PC layout's floating glass sidebar; it folds to an icon rail (§40). |
| `TabletNav.tsx` | The tablet layout's rail: one icon per group, the profile at the foot. |
| `useClosedGroups.ts` | The sidebar groups the reader folded away, remembered in this browser. |
| `useFoldedSidebar.ts` | Whether the PC sidebar is folded to its icon rail. |
| `useNavGroups.ts` | The navigation this reader can actually use. |
| `UserMenu.tsx` | The signed-in reader's picture, at the size each layout wants. |
| `useSettledPage.ts` | Whether the page has finished arriving. |
| `useShellDevice.ts` | Which of the three shell layouts fits this width. |

## Entry points and exports

- `HeaderControls.tsx` — `Breadcrumbs`, `ThemeButton`, `LiveChip`, `PaletteButton`
- `ImpersonationBar.tsx` — `ImpersonationBar`
- `NavList.tsx` — `NavList`
- `PhoneNav.tsx` — `PhoneTabs`, `PhoneSheet`, `PhoneNavigation`
- `ShellContent.tsx` — `ShellContent`
- `ShellHeader.tsx` — `ShellHeader`
- `Sidebar.tsx` — `Sidebar`
- `TabletNav.tsx` — `TabletRail`, `GroupChips`
- `useClosedGroups.ts` — `useClosedGroups`
- `useFoldedSidebar.ts` — `useFoldedSidebar`
- `useNavGroups.ts` — `useNavGroups`, `useNavCounters`
- `UserMenu.tsx` — `ShellAvatar`, `UserMenu`
- `useSettledPage.ts` — `useSettledPage`
- `useShellDevice.ts` — `useShellDevice`

## Neighbours

Uses: [`src`](../../docs.md), [`src/api`](../../api/docs.md), [`src/app`](../docs.md), [`src/app/navigation`](../navigation/docs.md), [`src/auth`](../../auth/docs.md), [`src/commands`](../../commands/docs.md), [`src/components`](../../components/docs.md), [`src/components/ProblemPage`](../../components/ProblemPage/docs.md), [`src/components/notifications`](../../components/notifications/docs.md), [`src/hooks`](../../hooks/docs.md), [`src/lib`](../../lib/docs.md), [`src/live`](../../live/docs.md), [`src/settings`](../../settings/docs.md), [`src/theme`](../../theme/docs.md).

Used by: [`src/app`](../docs.md).

Part of [`src/app`](../docs.md).
