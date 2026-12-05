import { useAuth } from "@/auth/AuthProvider";
import { useFeatures, type FeatureKey } from "@/settings/features";

/** One permission or role, or several. */
export type OneOrMany<T> = T | readonly T[];

/** `any`: one of them is enough. `all`: every one is needed. */
export type Match = "any" | "all";

export const asList = <T,>(value: OneOrMany<T> | undefined): readonly T[] =>
  value === undefined ? [] : Array.isArray(value) ? (value as readonly T[]) : [value as T];

/**
 * What the reader may do, asked the way a page asks it.
 *
 * `useCan("tasks.manage")`, `useCan(["a", "b"])` (any of them) or
 * `useCan(["a", "b"], "all")`. An empty list asks for nothing and is allowed,
 * so a gate with no requirement is a gate that is open.
 */
export function useCan(permissions: OneOrMany<string>, match: Match = "any"): boolean {
  const { can } = useAuth();
  const wanted = asList(permissions);
  if (wanted.length === 0) return true;
  return match === "all" ? wanted.every((permission) => can(permission)) : wanted.some((permission) => can(permission));
}

/**
 * Whether the reader's role is one of `roles` — matched on the role's code,
 * case-insensitively, because codes are written `ADMINISTRATOR` on the server
 * and `administrator` in a page as often as not.
 *
 * Prefer a permission where one exists: a role is *who* somebody is and a
 * permission is *what they may do*, and the second survives a role being
 * renamed or split. A role check is for the screen that is genuinely about
 * the role — a welcome for a manager, a banner for an auditor.
 */
export function useRole(roles: OneOrMany<string>): boolean {
  const { profile } = useAuth();
  const wanted = asList(roles).map((role) => role.toLowerCase());
  if (wanted.length === 0) return true;
  const mine = profile?.role.code.toLowerCase();
  return mine !== undefined && wanted.includes(mine);
}

/** Whether every flag named is on for this reader (§27); none named is on. */
export function useFeatureOn(features: OneOrMany<FeatureKey>): boolean {
  const on = useFeatures();
  return asList(features).every((feature) => on(feature));
}

/** Whether the profile — and so every answer above — is still on its way. */
export function useAccessLoading(): boolean {
  return useAuth().loading;
}

/** Everything a gate can require, in one shape. */
export interface Requirement {
  /** Permission codes, matched by `match`. */
  permissions?: OneOrMany<string>;
  /** How `permissions` combine; any by default. */
  match?: Match;
  /** Role codes; the reader's role must be one of them. */
  roles?: OneOrMany<string>;
  /** Feature flags; every one must be on. */
  features?: OneOrMany<FeatureKey>;
}

/** Why a requirement is not met, or null when it is. */
export type Refusal = { reason: "permission"; missing: string[] } | { reason: "role"; roles: string[] } | { reason: "feature" };

/**
 * The verdict on a whole `Requirement`, with the reason it fails.
 *
 * A switched-off feature is reported before a missing permission: a reader
 * told "your role does not include this" goes and asks for a role that would
 * not have helped.
 */
export function useAccess({ permissions, match = "any", roles, features }: Requirement): { allowed: boolean; loading: boolean; refusal: Refusal | null } {
  const { can, loading } = useAuth();
  const featureOn = useFeatureOn(features ?? []);
  const roleOk = useRole(roles ?? []);
  const permitted = useCan(permissions ?? [], match);
  let refusal: Refusal | null = null;
  if (!featureOn) refusal = { reason: "feature" };
  else if (!roleOk) refusal = { reason: "role", roles: [...asList(roles)] };
  else if (!permitted) refusal = { reason: "permission", missing: asList(permissions).filter((permission) => !can(permission)) };
  return { allowed: refusal === null, loading, refusal };
}
