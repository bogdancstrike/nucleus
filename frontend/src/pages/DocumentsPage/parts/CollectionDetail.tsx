import { Button, Segmented, Skeleton } from "antd";
import { ArrowLeftOutlined } from "@ant-design/icons";

import { AskPanel } from "@/components/knowledge/AskPanel";
import { DocumentsPanel } from "@/components/knowledge/DocumentsPanel";

import { CollectionHeader } from "./CollectionHeader";
import { LibraryOverview } from "./LibraryOverview";

import type { DocumentsPageData } from "../useDocumentsPage";

/**
 * The chosen collection — its header, its documents and its questions — or,
 * with none chosen, the library overview.
 */
export function CollectionDetail({ page }: { page: DocumentsPageData }) {
  const {
    setModal,
    threadId,
    tab,
    list,
    activeId,
    collection,
    remove,
    setTab,
    setThread,
    openCitation,
    openDocument,
    collections,
    also,
    setAlso,
    select,
  } = page;
  return (
    <section className="nx-kn-main nx-glass" data-testid="collection-detail">
      {!activeId && <LibraryOverview page={page} />}
      {activeId && !collection && <Skeleton active paragraph={{ rows: 8 }} />}
      {collection && (
        <>
          <Button
            type="text"
            icon={<ArrowLeftOutlined />}
            className="nx-kn-back"
            onClick={() => select(null)}
            data-testid="collection-back"
          >
            All collections
          </Button>
          <CollectionHeader collection={collection} onEdit={() => setModal("edit")} onRemove={() => remove.mutate(collection.id)} />

          <Segmented
            className="nx-kn-tabs"
            value={tab}
            onChange={(value) => setTab(value as "ask" | "documents")}
            options={[
              { value: "documents", label: `Documents · ${collection.counts.documents}` },
              { value: "ask", label: "Ask" },
            ]}
            data-testid="collection-tabs"
          />

          {tab === "ask" ? (
            <AskPanel
              collection={collection}
              threadId={threadId}
              onThread={setThread}
              onCite={openCitation}
              others={collections}
              also={also}
              onAlso={setAlso}
            />
          ) : (
            <DocumentsPanel
              collection={collection}
              supported={list.data?.supported_extensions ?? []}
              maxBytes={list.data?.max_document_bytes}
              onPreview={openDocument}
            />
          )}
        </>
      )}
    </section>
  );
}
