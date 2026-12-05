# `src/pages/showcase/docs/demos` — Component demos

One live demo per file, named `<component>.<variant>.tsx`; the showcase renders each and shows the same file as its code (`sources.ts`), so the sample cannot drift from the demo.

## Files

| File | What it is |
| --- | --- |
| `admin-map.card.tsx` | Default export `AdminMapCard`. |
| `alert.tones.tsx` | Default export `AlertTones`. |
| `audit-diff.basic.tsx` | Default export `AuditDiffBasic`. |
| `auto-refresh.basic.tsx` | Default export `AutoRefreshBasic`. |
| `badge.basic.tsx` | Default export `BadgeBasic`. |
| `button.states.tsx` | Default export `ButtonStates`. |
| `button.vocabulary.tsx` | Default export `ButtonVocabulary`. |
| `card.basic.tsx` | Default export `CardBasic`. |
| `chart-card.bar.tsx` | Default export `ChartCardBar`. |
| `chart-card.states.tsx` | Default export `ChartCardStates`. |
| `chart-preview.kinds.tsx` | Default export `ChartPreviewKinds`. |
| `chart.latency.tsx` | Default export `ChartLatency`. |
| `collapse-all.basic.tsx` | Default export `CollapseAllBasic`. |
| `command-palette.open.tsx` | Default export `CommandPaletteOpen`. |
| `date-picker.basic.tsx` | Default export `DatePickerBasic`. |
| `descriptions.basic.tsx` | Default export `DescriptionsBasic`. |
| `drawer.basic.tsx` | Default export `DrawerBasic`. |
| `dropdown.menu.tsx` | Default export `DropdownMenu`. |
| `edge-tag.colours.tsx` | Default export `EdgeTagColours`. |
| `empty-state.shapes.tsx` | Default export `EmptyStateShapes`. |
| `export-button.basic.tsx` | Default export `ExportButtonBasic`. |
| `failure-alert.kinds.tsx` | Default export `FailureAlertKinds`. |
| `feedback.toasts.tsx` | Default export `FeedbackToasts`. |
| `filter-bar.pills.tsx` | Default export `FilterBarPills`. |
| `form.basic.tsx` | Default export `FormBasic`. |
| `framework.confirm-action.tsx` | Default export `FrameworkConfirmAction`. |
| `framework.data-table.tsx` | A stand-in for the server: sorts and pages what it is asked for. |
| `framework.form-drawer.tsx` | A stand-in for a mutation: the server refuses an unsafe link on its field. |
| `framework.formats.tsx` | Default export `FrameworkFormats`. |
| `framework.gates.tsx` | Default export `FrameworkGates`. |
| `framework.page-scaffold.tsx` | Default export `FrameworkPageScaffold`. |
| `framework.query-boundary.tsx` | A stand-in for `useQuery(...)`, so every state can be shown. |
| `framework.route-guard.tsx` | In the router it wraps the routes it guards: <Route element={<RouteGuard permissions="audit.view" />}> <Route path="admin/audit" element={<AuditExplorerPage />} /> </Route> Here, a route nobody may open, so the… |
| `framework.url-param.tsx` | Default export `FrameworkUrlParam`. |
| `glass-panel.basic.tsx` | Default export `GlassPanelBasic`. |
| `highlighted-text.basic.tsx` | Default export `HighlightedTextBasic`. |
| `icons.gallery.tsx` | Default export `IconsGallery`. |
| `input.pill.tsx` | Default export `InputPill`. |
| `kanban-card.tile.tsx` | Default export `KanbanCardTileDemo`. |
| `kpi-tile.admin.tsx` | Default export `KpiTileAdmin`. |
| `modal.basic.tsx` | Default export `ModalBasic`. |
| `name-modal.basic.tsx` | Default export `NameModalBasic`. |
| `overlay.tooltip-popover.tsx` | Default export `OverlayTooltipPopover`. |
| `page-header.basic.tsx` | Default export `PageHeaderBasic`. |
| `page-header.detail.tsx` | Default export `PageHeaderDetail`. |
| `pagination.basic.tsx` | Default export `PaginationBasic`. |
| `people-picker.basic.tsx` | Default export `PeoplePickerBasic`. |
| `person-avatar.basic.tsx` | Default export `PersonAvatarBasic`. |
| `problem-page.kinds.tsx` | Default export `ProblemPageKinds`. |
| `progress.basic.tsx` | Default export `ProgressBasic`. |
| `segmented.basic.tsx` | Default export `SegmentedBasic`. |
| `segmented.icons.tsx` | Default export `SegmentedIcons`. |
| `select.basic.tsx` | Default export `SelectBasic`. |
| `selection.controls.tsx` | Default export `SelectionControls`. |
| `skeleton.basic.tsx` | Default export `SkeletonBasic`. |
| `stat-card.polarity.tsx` | Default export `StatCardPolarity`. |
| `stat-card.states.tsx` | Default export `StatCardStates`. |
| `status-tag.tones.tsx` | Default export `StatusTagTones`. |
| `status-tag.vocabulary.tsx` | Default export `StatusTagVocabulary`. |
| `steps.vertical.tsx` | Default export `StepsVertical`. |
| `steps.wizard.tsx` | Default export `StepsWizard`. |
| `table.glass-rows.tsx` | Default export `TableGlassRows`. |
| `table.selection-bulk.tsx` | Default export `TableSelectionBulk`. |
| `table.states.tsx` | Default export `TableStates`. |
| `tabs.line.tsx` | Default export `TabsLine`. |
| `tabs.pill.tsx` | Default export `TabsPill`. |
| `tag-chip.basic.tsx` | Default export `TagChipBasic`. |
| `tag.basic.tsx` | Default export `TagBasic`. |
| `timeline.antd.tsx` | Default export `TimelineAntd`. |
| `timeline.feed.tsx` | Default export `TimelineFeed`. |
| `tokens.colours.tsx` | Default export `TokensColours`. |
| `tokens.density.tsx` | Default export `TokensDensity`. |
| `tokens.shape.tsx` | Default export `TokensShape`. |
| `tokens.type.tsx` | Default export `TokensType`. |
| `widget-card.modes.tsx` | Default export `WidgetCardModes`. |

## Entry points and exports

- `admin-map.card.tsx` — `default (AdminMapCard)`
- `alert.tones.tsx` — `default (AlertTones)`
- `audit-diff.basic.tsx` — `default (AuditDiffBasic)`
- `auto-refresh.basic.tsx` — `default (AutoRefreshBasic)`
- `badge.basic.tsx` — `default (BadgeBasic)`
- `button.states.tsx` — `default (ButtonStates)`
- `button.vocabulary.tsx` — `default (ButtonVocabulary)`
- `card.basic.tsx` — `default (CardBasic)`
- `chart-card.bar.tsx` — `default (ChartCardBar)`
- `chart-card.states.tsx` — `default (ChartCardStates)`
- `chart-preview.kinds.tsx` — `default (ChartPreviewKinds)`
- `chart.latency.tsx` — `default (ChartLatency)`
- `collapse-all.basic.tsx` — `default (CollapseAllBasic)`
- `command-palette.open.tsx` — `default (CommandPaletteOpen)`
- `date-picker.basic.tsx` — `default (DatePickerBasic)`
- `descriptions.basic.tsx` — `default (DescriptionsBasic)`
- `drawer.basic.tsx` — `default (DrawerBasic)`
- `dropdown.menu.tsx` — `default (DropdownMenu)`
- `edge-tag.colours.tsx` — `default (EdgeTagColours)`
- `empty-state.shapes.tsx` — `default (EmptyStateShapes)`
- `export-button.basic.tsx` — `default (ExportButtonBasic)`
- `failure-alert.kinds.tsx` — `default (FailureAlertKinds)`
- `feedback.toasts.tsx` — `default (FeedbackToasts)`
- `filter-bar.pills.tsx` — `default (FilterBarPills)`
- `form.basic.tsx` — `default (FormBasic)`
- `framework.confirm-action.tsx` — `default (FrameworkConfirmAction)`
- `framework.data-table.tsx` — `default (FrameworkDataTable)`
- `framework.form-drawer.tsx` — `default (FrameworkFormDrawer)`
- `framework.formats.tsx` — `default (FrameworkFormats)`
- `framework.gates.tsx` — `default (FrameworkGates)`
- `framework.page-scaffold.tsx` — `default (FrameworkPageScaffold)`
- `framework.query-boundary.tsx` — `default (FrameworkQueryBoundary)`
- `framework.route-guard.tsx` — `default (FrameworkRouteGuard)`
- `framework.url-param.tsx` — `default (FrameworkUrlParam)`
- `glass-panel.basic.tsx` — `default (GlassPanelBasic)`
- `highlighted-text.basic.tsx` — `default (HighlightedTextBasic)`
- `icons.gallery.tsx` — `default (IconsGallery)`
- `input.pill.tsx` — `default (InputPill)`
- `kanban-card.tile.tsx` — `default (KanbanCardTileDemo)`
- `kpi-tile.admin.tsx` — `default (KpiTileAdmin)`
- …and the remaining files' default exports, one per file.

## Neighbours

Uses: [`src/api`](../../../../api/docs.md), [`src/components`](../../../../components/docs.md), [`src/components/ProblemPage`](../../../../components/ProblemPage/docs.md), [`src/components/audit`](../../../../components/audit/docs.md), [`src/components/charts`](../../../../components/charts/docs.md), [`src/components/dashboards`](../../../../components/dashboards/docs.md), [`src/components/health`](../../../../components/health/docs.md), [`src/components/kanban`](../../../../components/kanban/docs.md), [`src/components/records`](../../../../components/records/docs.md), [`src/framework`](../../../../framework/docs.md), [`src/pages/showcase/docs`](../docs.md), [`src/theme`](../../../../theme/docs.md).

Part of [`src/pages/showcase/docs`](../docs.md).
