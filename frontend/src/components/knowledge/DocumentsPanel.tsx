import { useMemo, useState } from "react";
import { useQuery } from "@tanstack/react-query";
import { Input, Typography } from "antd";
import { SearchOutlined } from "@ant-design/icons";

import { knowledgeApi, type CollectionDetail, type KnowledgeDocument } from "@/api/knowledge";
import { EmptyState } from "@/components/EmptyState";
import { NameModal } from "@/components/NameModal";
import { useUrlParam } from "@/framework";
import { queryKeys } from "@/lib/queryKeys";

import { DocumentRow } from "./documents/DocumentRow";
import { DropZone } from "./documents/DropZone";
import { MoveModal } from "./documents/MoveModal";
import { StatusFilter, inView, type StatusView } from "./documents/StatusFilter";
import { DEFAULT_MAX_BYTES, useUploadTray } from "./documents/uploads";
import { UploadTray } from "./documents/UploadTray";
import { useDocumentActions } from "./documents/useDocumentActions";

const { Text } = Typography;

/**
 * The files of one collection (§44): drop several at once, watch each one
 * upload (cancel or retry it), then watch it being read — queued, reading,
 * splitting, indexing, ready — or see why it failed and read it again.
 * Filtered by status (`?status=`), and each one renamed, moved or removed.
 */
export function DocumentsPanel({
  collection,
  supported,
  maxBytes = DEFAULT_MAX_BYTES,
  onPreview,
}: {
  collection: CollectionDetail;
  supported: string[];
  maxBytes?: number;
  onPreview: (document: KnowledgeDocument) => void;
}) {
  const [term, setTerm] = useState("");
  const { tray, accept, send, dismiss } = useUploadTray(collection, supported, maxBytes);
  const { reprocess, remove, rename, renaming, setRenaming, move, moving, setMoving, conflict, setConflict } =
    useDocumentActions(collection);
  const [view, setView] = useUrlParam<StatusView>("status", {
    fallback: "all",
    allowed: ["all", "ready", "reading", "failed"],
  });
  const all = useQuery({
    queryKey: queryKeys.knowledgeCollections(),
    queryFn: ({ signal }) => knowledgeApi.list({}, signal),
    enabled: collection.can_edit,
  });
  const targets = (all.data?.items ?? []).filter((item) => item.can_edit && item.id !== collection.id);

  const documents = useMemo(() => {
    const needle = term.trim().toLowerCase();
    return collection.documents.filter(
      (d) => inView(d, view) && (!needle || d.file.name.toLowerCase().includes(needle)),
    );
  }, [collection.documents, term, view]);
  const empty = collection.documents.length === 0;

  return (
    <div className="nx-kn-docs" data-testid="documents-panel">
      {collection.can_edit && (
        <DropZone supported={supported} maxBytes={maxBytes} empty={empty} onFiles={accept} />
      )}

      {tray.length > 0 && (
        <UploadTray tray={tray} onRetry={(item) => void send(item)} onDismiss={dismiss} />
      )}

      {empty && !tray.length ? (
        !collection.can_edit && (
          <EmptyState title="No documents yet" hint="The owner has not added any files to this collection yet." />
        )
      ) : (
        <>
          {collection.documents.length > 3 && (
            <Input
              allowClear
              prefix={<SearchOutlined />}
              placeholder="Find a document"
              value={term}
              onChange={(event) => setTerm(event.target.value)}
              className="nx-kn-docsearch"
              data-testid="documents-search"
            />
          )}
          <StatusFilter documents={collection.documents} value={view} onChange={setView} />
          {!documents.length && (
            <Text type="secondary">
              {term ? "No document is called that." : "No document is in that state."}
            </Text>
          )}
          <ul className="nx-kn-doclist">
            {documents.map((document) => (
              <DocumentRow
                key={document.id}
                document={document}
                canEdit={collection.can_edit}
                reprocessing={reprocess.isPending && reprocess.variables?.id === document.id}
                onPreview={() => onPreview(document)}
                onReprocess={() => reprocess.mutate(document)}
                onRename={() => setRenaming(document)}
                onRemove={() => remove.mutate(document)}
                onMove={targets.length ? () => setMoving(document) : undefined}
              />
            ))}
          </ul>
        </>
      )}

      <MoveModal
        document={moving}
        targets={targets}
        saving={move.isPending}
        conflict={conflict}
        onTarget={() => setConflict(null)}
        onClose={() => setMoving(null)}
        onMove={(to) => moving && move.mutate({ document: moving, to })}
      />

      <NameModal
        open={renaming !== null}
        title="Rename document"
        label="File name"
        okText="Rename"
        initial={renaming?.file.name ?? ""}
        saving={rename.isPending}
        onClose={() => setRenaming(null)}
        onSubmit={(name) => renaming && rename.mutate({ document: renaming, name })}
      />
    </div>
  );
}
