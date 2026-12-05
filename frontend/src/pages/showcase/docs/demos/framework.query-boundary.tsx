import { Segmented } from "antd";
import { useState } from "react";

import { ApiError } from "@/api/client";
import { EmptyState, QueryBoundary } from "@/framework";

const STATES = ["Loading", "Failed", "Empty", "Answer", "Refresh failed"] as const;
type State = (typeof STATES)[number];

/** A stand-in for `useQuery(...)`, so every state can be shown. */
function fakeQuery(state: State) {
  const error = new ApiError(500, { error: "demo", message: "The database did not answer." }, "demo-1");
  return {
    data: state === "Answer" || state === "Refresh failed" ? ["Nightly export", "Index rebuild"] : state === "Empty" ? [] : undefined,
    error: state === "Failed" || state === "Refresh failed" ? error : null,
    isPending: state === "Loading",
    isError: state === "Failed" || state === "Refresh failed",
    isFetching: false,
    refetch: () => Promise.resolve(),
  } as never;
}

export default function FrameworkQueryBoundary() {
  const [state, setState] = useState<State>("Answer");
  return (
    <div className="nx-doc-col">
      <Segmented options={[...STATES]} value={state} onChange={(value) => setState(value)} />
      <QueryBoundary<string[]> query={fakeQuery(state)} empty={<EmptyState compact title="No jobs have run" />} errorTitles={{ failed: "The jobs could not be loaded" }}>
        {(jobs) => (
          <ul>
            {jobs.map((job) => (
              <li key={job}>{job}</li>
            ))}
          </ul>
        )}
      </QueryBoundary>
    </div>
  );
}
