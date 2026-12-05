import type { ReactNode } from "react";

import type { FeatureKey } from "@/settings/features";

import { useAccess, type Match, type OneOrMany, type Requirement } from "./useAccess";

interface GateProps {
  children: ReactNode;
  /** What to draw instead when the reader may not have it. Nothing by default. */
  fallback?: ReactNode;
  /**
   * What to draw while the profile is still loading. Nothing by default: a
   * fallback that flashes for a reader who *is* allowed reads as a refusal.
   */
  loading?: ReactNode;
}

/**
 * Its children for a reader who meets `requirement`, `fallback` otherwise.
 * The three named gates below are this with one requirement each; reach for
 * `Gate` itself when a control needs two at once (a flag *and* a permission).
 */
export function Gate({ children, fallback = null, loading = null, ...requirement }: GateProps & Requirement) {
  const access = useAccess(requirement);
  if (access.loading) return <>{loading}</>;
  return <>{access.allowed ? children : fallback}</>;
}

/**
 * Only for readers whose role is one of `roles`.
 *
 * ```tsx
 * <RoleRequired roles={["ADMINISTRATOR", "MANAGER"]} fallback={<ReadOnlyNote />}>
 *   <TeamSettings />
 * </RoleRequired>
 * ```
 */
export function RoleRequired({ roles, ...gate }: GateProps & { roles: OneOrMany<string> }) {
  return <Gate roles={roles} {...gate} />;
}

/**
 * Only for readers holding the permission — or any of several, or with
 * `match="all"` every one.
 *
 * ```tsx
 * <PermissionRequired permissions="tasks.manage"><NewTaskButton /></PermissionRequired>
 * ```
 */
export function PermissionRequired({ permissions, match, ...gate }: GateProps & { permissions: OneOrMany<string>; match?: Match }) {
  return <Gate permissions={permissions} match={match ?? "any"} {...gate} />;
}

/** Only while every flag named is on for this reader (§27). */
export function FeatureRequired({ features, ...gate }: GateProps & { features: OneOrMany<FeatureKey> }) {
  return <Gate features={features} {...gate} />;
}
