import type { TableProps } from "antd";
import type { SorterResult, SortOrder } from "antd/es/table/interface";
import type { ReactNode } from "react";

import { EmptyState } from "@/components/EmptyState";
import { FailureAlert } from "@/components/FailureAlert";
import { ResponsiveTable, type RowCard } from "@/components/listing/ResponsiveTable";
import { useAppearance } from "@/theme/AppearanceProvider";

import type { TableState } from "./useTableState";

/** A column's key, or its `dataIndex` joined with dots — what the server is told to sort by. */
function keyText(value: unknown): string {
  if (Array.isArray(value)) return value.map((part) => keyText(part)).join(".");
  return typeof value === "string" || typeof value === "number" || typeof value === "bigint" ? String(value) : "";
}

function columnKey(column: { key?: unknown; dataIndex?: unknown }): string {
  return keyText(column.key ?? column.dataIndex);
}

/** One page of rows, as the list endpoints answer. */
export interface PageOf<T> {
  items: T[];
  total: number;
}

export interface DataTableProps<T extends object> extends Omit<TableProps<T>, "dataSource" | "loading" | "pagination" | "onChange"> {
  /** The query for the current page. Its data stays on screen while the next page loads. */
  query: { data?: PageOf<T>; isPending: boolean; isFetching?: boolean; isError: boolean; error: unknown; refetch: () => unknown };
  /** Where the table is — from `useTableState`, or your own state. */
  state: TableState;
  /** Called with what changed: a page, a page size, a sort. */
  onStateChange: (next: Partial<TableState>) => void;
  /** How a row reads as a card on a phone. */
  card: (row: T) => RowCard;
  /** What an empty table says. `filtered` tells nothing-yet from nothing-matches. */
  empty?: ReactNode;
  /** Whether filters are narrowing the list, for the default empty state's wording. */
  filtered?: boolean;
}

/**
 * A server-paged, server-sorted table that turns into cards on a phone.
 *
 * ```tsx
 * const [state, setState] = useTableState();
 * const jobs = useQuery({ queryKey: queryKeys.jobs(state), queryFn: () => api.jobs(state), placeholderData: keepPreviousData });
 * <DataTable rowKey="id" columns={columns} query={jobs} state={state} onStateChange={setState} card={(job) => ({ title: job.name })} />
 * ```
 *
 * A column is server-sortable when it has `sorter: true`; the table reports
 * its `key` (or `dataIndex`) and direction, and shows the current one. Row
 * height follows the reader's density setting. A failure with rows on screen
 * keeps the rows and says so above them; a failure with none is the failure.
 */
export function DataTable<T extends object>({ query, state, onStateChange, card, empty, filtered = false, columns, size, ...table }: DataTableProps<T>) {
  const { density } = useAppearance();
  if (query.isError && !query.data) return <FailureAlert error={query.error} onRetry={() => void query.refetch()} />;
  const sorted: TableProps<T>["columns"] = columns?.map((column) => {
    if (column.sorter !== true) return column;
    const key = columnKey(column);
    const sortOrder: SortOrder = state.sort === key ? (state.order === "asc" ? "ascend" : state.order === "desc" ? "descend" : null) : null;
    return { ...column, sortOrder };
  });
  const onChange: TableProps<T>["onChange"] = (pagination, _filters, sorter) => {
    const one: SorterResult<T> | undefined = Array.isArray(sorter) ? sorter[0] : sorter;
    const sort = one?.order ? keyText(one.columnKey ?? one.field) : null;
    const order = one?.order === "ascend" ? "asc" : one?.order === "descend" ? "desc" : null;
    if (sort !== state.sort || order !== state.order) {
      onStateChange({ sort, order });
      return;
    }
    if (pagination.pageSize && pagination.pageSize !== state.pageSize) onStateChange({ pageSize: pagination.pageSize });
    else if (pagination.current && pagination.current !== state.page) onStateChange({ page: pagination.current });
  };
  return (
    <>
      {query.isError && <FailureAlert error={query.error} onRetry={() => void query.refetch()} />}
      <ResponsiveTable<T>
        {...table}
        columns={sorted}
        card={card}
        size={size ?? (density === "compact" ? "small" : "middle")}
        dataSource={query.data?.items ?? []}
        loading={query.isPending || Boolean(query.isFetching)}
        onChange={onChange}
        pagination={{ current: state.page, pageSize: state.pageSize, total: query.data?.total ?? 0, showSizeChanger: true, hideOnSinglePage: (query.data?.total ?? 0) <= 10 }}
        locale={{
          emptyText: empty ?? (filtered ? <EmptyState compact title="Nothing matches these filters" /> : <EmptyState compact title="Nothing here yet" />),
        }}
      />
    </>
  );
}
