/**
 * The platform's page framework: the pieces every page is built from, from
 * one import (see `docs.md` beside this file, and /showcase/components →
 * Framework for each one live).
 *
 * ```ts
 * import { PermissionRequired, QueryBoundary, PageScaffold, DataTable, useTableState } from "@/framework";
 * ```
 */

// Access
export { Gate, FeatureRequired, PermissionRequired, RoleRequired } from "./access/gates";
export { RouteGuard } from "./access/RouteGuard";
export { useAccess, useAccessLoading, useCan, useFeatureOn, useRole, type Match, type OneOrMany, type Refusal, type Requirement } from "./access/useAccess";

// Data
export { ConfirmAction, type ConfirmActionProps } from "./data/ConfirmAction";
export { DataTable, type DataTableProps, type PageOf } from "./data/DataTable";
export { isEmptyAnswer, QueryBoundary, type QueryBoundaryProps } from "./data/QueryBoundary";
export { useTableState, type SortOrder, type TableState, type TableStateOptions } from "./data/useTableState";

// State in the address
export { applyParamChanges, useUrlOverlay, useUrlParam, useUrlParams, useUrlState, type ParamChanges, type UrlParamOptions } from "./state/useUrlParam";

// Layout and forms
export { PageScaffold, type PageScaffoldProps } from "./layout/PageScaffold";
export { FormDrawer, type FormDrawerProps } from "./forms/FormDrawer";

// Display
export { DateValue, formatMoney, Money, NumberValue } from "./display/formats";

// The shared components the framework is built on, from the same import.
export { EmptyState, NoResults } from "@/components/EmptyState";
export { FailureAlert, failureKind, type FailureKind } from "@/components/FailureAlert";
export { PageHeader } from "@/components/PageHeader";
export { StatusTag, statusTone, humanStatus, type StatusTone } from "@/components/StatusTag";
export { ListBar, ListPanel } from "@/components/listing/ListBar";
export { ResponsiveTable, type RowCard } from "@/components/listing/ResponsiveTable";
