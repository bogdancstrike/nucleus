import { useMemo, useState } from "react";

import { DataTable, StatusTag, type TableState } from "@/framework";

interface Job { id: string; name: string; status: string; runs: number }

const ALL: Job[] = Array.from({ length: 57 }, (_, i) => ({
  id: `job-${i + 1}`,
  name: `Job ${String(i + 1).padStart(2, "0")}`,
  status: ["DONE", "PROCESSING", "BLOCKED"][i % 3]!,
  runs: (i * 37) % 100,
}));

/** A stand-in for the server: sorts and pages what it is asked for. */
function serve({ page, pageSize, sort, order }: TableState) {
  const rows = [...ALL];
  if (sort) rows.sort((a, b) => (a[sort as keyof Job] < b[sort as keyof Job] ? -1 : 1) * (order === "desc" ? -1 : 1));
  return { items: rows.slice((page - 1) * pageSize, page * pageSize), total: rows.length };
}

export default function FrameworkDataTable() {
  // In a page: const [state, setState] = useTableState(); — the same, kept in the address.
  const [state, setState] = useState<TableState>({ page: 1, pageSize: 10, sort: null, order: null });
  const data = useMemo(() => serve(state), [state]);
  const query = { data, isPending: false, isError: false, error: null, refetch: () => undefined };
  return (
    <DataTable<Job>
      rowKey="id"
      query={query}
      state={state}
      onStateChange={(next) => setState((current) => ({ ...current, ...(("sort" in next || "pageSize" in next) && { page: 1 }), ...next }))}
      card={(job) => ({ title: job.name, pill: <StatusTag status={job.status} />, right: job.runs })}
      columns={[
        { title: "Name", dataIndex: "name", sorter: true },
        { title: "Status", dataIndex: "status", render: (status: string) => <StatusTag status={status} /> },
        { title: "Runs", dataIndex: "runs", sorter: true, align: "right" },
      ]}
    />
  );
}
