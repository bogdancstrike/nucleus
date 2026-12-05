import { useCallback } from "react";
import { useSearchParams } from "react-router-dom";

import { applyParamChanges } from "@/hooks/useUrlState";

export type SortOrder = "asc" | "desc";

/** A server-paged table's position, as the API is asked for it. */
export interface TableState {
  page: number;
  pageSize: number;
  sort: string | null;
  order: SortOrder | null;
}

export interface TableStateOptions {
  /** Rows per page when the address names none. */
  pageSize?: number;
  /** Prefix for the keys, when one page has two tables: `jobs.` gives `?jobs.page=`. */
  prefix?: string;
}

const positive = (raw: string | null, fallback: number) => {
  const value = Number(raw);
  return Number.isInteger(value) && value > 0 ? value : fallback;
};

/**
 * Page, page size and sort for a server-paged table, kept in the address.
 *
 * Changing the sort or the page size goes back to page one — page seven of a
 * different order is a page of rows nobody asked for. Every change replaces
 * the history entry: paging is moving within a place, not going somewhere.
 */
export function useTableState({ pageSize: defaultSize = 20, prefix = "" }: TableStateOptions = {}): [TableState, (next: Partial<TableState>) => void] {
  const [params, setParams] = useSearchParams();
  const key = (name: string) => `${prefix}${name}`;
  const order = params.get(key("order"));
  const state: TableState = {
    page: positive(params.get(key("page")), 1),
    pageSize: positive(params.get(key("size")), defaultSize),
    sort: params.get(key("sort")),
    order: order === "asc" || order === "desc" ? order : null,
  };
  const set = useCallback(
    (next: Partial<TableState>) =>
      setParams(
        (current) => {
          const resets = ("sort" in next || "order" in next || "pageSize" in next) && !("page" in next);
          const page = resets ? 1 : next.page;
          return applyParamChanges(current, {
            ...(page !== undefined && { [key("page")]: page === 1 ? null : page }),
            ...("pageSize" in next && { [key("size")]: next.pageSize === defaultSize ? null : next.pageSize }),
            ...("sort" in next && { [key("sort")]: next.sort }),
            ...("order" in next && { [key("order")]: next.order }),
          });
        },
        { replace: true },
      ),
    // eslint-disable-next-line react-hooks/exhaustive-deps
    [defaultSize, prefix, setParams],
  );
  return [state, set];
}
