import type { ReactNode } from "react";
import { Outlet } from "react-router-dom";

import { RouteLoading } from "@/app/routes/lazyPage";
import { ProblemPage } from "@/components/ProblemPage";

import { useAccess, type Requirement } from "./useAccess";

/**
 * A route the reader may only open when they meet `requirement`.
 *
 * ```tsx
 * <Route element={<RouteGuard permissions="audit.view" />}>
 *   <Route path="admin/audit" element={<AuditExplorerPage />} />
 * </Route>
 * ```
 *
 * The refusal is the platform's own problem page, saying why: switched off
 * for a flag, "your role does not include this" with the missing permission
 * for the rest. Used as a layout route it renders the matched child through
 * `<Outlet />`; given children it renders those.
 *
 * The shell already refuses routes whose *navigation entry* carries a
 * permission or a flag; this is for addresses that have no entry of their
 * own — a detail page, a builder, a second view of a list.
 */
export function RouteGuard({ children, ...requirement }: Requirement & { children?: ReactNode }) {
  const { allowed, loading, refusal } = useAccess(requirement);
  if (loading) return <RouteLoading />;
  if (!allowed && refusal?.reason === "feature") return <ProblemPage kind="switched_off" />;
  if (!allowed) return <ProblemPage kind="forbidden" missing={refusal?.reason === "permission" ? refusal.missing : []} />;
  return <>{children ?? <Outlet />}</>;
}
