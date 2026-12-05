import { QueryClient, QueryClientProvider, type QueryKey } from "@tanstack/react-query";
import { useState, type ReactNode } from "react";

/**
 * A real component that reads its own query, given fixed data instead: the
 * cache is seeded under the component's own keys and never refetches, so the
 * component draws exactly as on its page and asks the server for nothing; a
 * query left unseeded stays idle rather than reaching for the network.
 */
export function FixedQueries({ data, children }: { data: [QueryKey, unknown][]; children: ReactNode }) {
  const [client] = useState(() => {
    const seeded = new QueryClient({
      defaultOptions: { queries: { enabled: false, staleTime: Infinity, gcTime: Infinity, retry: false, refetchOnMount: false, refetchOnWindowFocus: false, refetchOnReconnect: false } },
    });
    for (const [key, value] of data) seeded.setQueryData(key, value);
    return seeded;
  });
  return <QueryClientProvider client={client}>{children}</QueryClientProvider>;
}
