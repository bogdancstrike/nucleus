/**
 * Where the documents page is, kept in the address so Back and a pasted link
 * both land in the same place: which collection (none means the library
 * overview), which tab (its documents by default, or asking it), which
 * conversation, and which other collections a question is also put to.
 */

import { useSearchParams } from "react-router-dom";

export type CollectionTab = "documents" | "ask";

export function useCollectionAddress() {
  const [params, setParams] = useSearchParams();

  const selectedId = params.get("collection");
  const threadId = params.get("thread");
  const tab: CollectionTab = params.get("tab") === "ask" ? "ask" : "documents";
  const also = (params.get("also") ?? "").split(",").filter(Boolean);

  /** Open a collection (a new place, so Back returns), on a tab. */
  function select(id: string | null, nextTab?: CollectionTab, status?: string) {
    const next = new URLSearchParams();
    if (id) next.set("collection", id);
    if (id && nextTab === "ask") next.set("tab", "ask");
    if (id && status) next.set("status", status);
    setParams(next);
  }
  function setTab(value: CollectionTab) {
    const next = new URLSearchParams(params);
    if (value === "documents") next.delete("tab");
    else next.set("tab", value);
    next.delete("status");
    setParams(next, { replace: true });
  }
  function setThread(id: string | null, collectionId: string | null) {
    const next = new URLSearchParams(params);
    if (collectionId) next.set("collection", collectionId);
    next.set("tab", "ask");
    if (id) next.set("thread", id);
    else next.delete("thread");
    setParams(next);
  }
  function setAlso(ids: string[]) {
    const next = new URLSearchParams(params);
    if (ids.length) next.set("also", ids.join(","));
    else next.delete("also");
    setParams(next, { replace: true });
  }

  return { selectedId, threadId, tab, also, select, setTab, setThread, setAlso };
}
