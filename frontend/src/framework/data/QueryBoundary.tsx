import type { UseQueryResult } from "@tanstack/react-query";
import { Skeleton } from "antd";
import type { ReactNode } from "react";

import { EmptyState } from "@/components/EmptyState";
import { FailureAlert, type FailureKind } from "@/components/FailureAlert";

/** The default test for "nothing to show": an empty list, or an `items` list that is empty. */
export function isEmptyAnswer(data: unknown): boolean {
  if (data === null || data === undefined) return true;
  if (Array.isArray(data)) return data.length === 0;
  if (typeof data === "object" && "items" in data && Array.isArray((data).items)) {
    return (data as { items: unknown[] }).items.length === 0;
  }
  return false;
}

export interface QueryBoundaryProps<T> {
  /** The TanStack query whose states this draws. */
  query: Pick<UseQueryResult<T>, "data" | "error" | "isPending" | "isError" | "refetch" | "isFetching">;
  /** The content, given the answer. Only called with data. */
  children: (data: T) => ReactNode;
  /** What loading looks like. A paragraph skeleton by default; size it like the content it stands for. */
  loading?: ReactNode;
  /** Rows the default skeleton draws. */
  skeletonRows?: number;
  /** What "nothing" looks like. A plain empty state by default; `false` draws the content anyway. */
  empty?: ReactNode | false;
  /** Whether an answer counts as nothing. Empty lists and `{items: []}` by default. */
  isEmpty?: (data: T) => boolean;
  /** Titles for the failure, by kind, when the defaults do not name the thing. */
  errorTitles?: Partial<Record<FailureKind, ReactNode>>;
}

/**
 * A query's four states — loading, failed, nothing, the answer — drawn the
 * same way on every page.
 *
 * ```tsx
 * <QueryBoundary query={jobs} empty={<EmptyState title="No jobs have run" />}>
 *   {(data) => <JobsTable rows={data.items} />}
 * </QueryBoundary>
 * ```
 *
 * Two decisions worth knowing:
 *
 * **A failed refresh keeps the answer on screen.** A list that was showing
 * forty rows and then fails a background refetch shows the forty rows with
 * the failure above them, not a page-sized error in their place: the reader
 * loses nothing they had, and learns it may be stale.
 *
 * **Retry is the query's own `refetch`**, offered only where retrying can help
 * — a 404 or 403 does not change by asking again (`FailureAlert` decides).
 */
export function QueryBoundary<T>({ query, children, loading, skeletonRows = 4, empty, isEmpty = isEmptyAnswer, errorTitles }: QueryBoundaryProps<T>) {
  const retry = () => void query.refetch();
  if (query.data === undefined) {
    if (query.isError) return <FailureAlert error={query.error} titles={errorTitles} onRetry={retry} />;
    if (query.isPending) {
      return (
        <>
          {loading ?? (
            <div data-testid="query-loading" aria-busy="true">
              <Skeleton active paragraph={{ rows: skeletonRows }} />
            </div>
          )}
        </>
      );
    }
  }
  const data = query.data as T;
  const stale = query.isError ? <FailureAlert error={query.error} titles={errorTitles} onRetry={retry} /> : null;
  if (empty !== false && isEmpty(data)) {
    return (
      <>
        {stale}
        {empty ?? <EmptyState title="Nothing here yet" />}
      </>
    );
  }
  return (
    <>
      {stale}
      {children(data)}
    </>
  );
}
