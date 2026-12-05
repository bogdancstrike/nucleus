import { useMutation } from "@tanstack/react-query";
import { App as AntApp } from "antd";
import { useState } from "react";

import { ApiError } from "@/api/client";
import { filesApi } from "@/api/files";
import { knowledgeApi, type CollectionDetail, type KnowledgeDocument } from "@/api/knowledge";

import { useRefreshCollection } from "./uploads";

/**
 * What can be done to a document already in the collection: read it again,
 * remove it, rename its file, or move it to another collection.
 *
 * A move takes the document's passages with it (no re-read). When the other
 * collection already holds the same file, the server answers 409 and the move
 * dialog says so, with a way to open that copy, rather than a passing toast.
 */
/** The target already holds the same file: where, to open it there. */
export interface MoveConflict {
  text: string;
  collectionId: string;
  name: string;
}

export function useDocumentActions(collection: CollectionDetail) {
  const { message } = AntApp.useApp();
  const refresh = useRefreshCollection(collection.id);
  const [renaming, setRenaming] = useState<KnowledgeDocument | null>(null);
  const [moving, setMoving] = useState<KnowledgeDocument | null>(null);
  const [conflict, setConflict] = useState<MoveConflict | null>(null);
  const reprocess = useMutation({
    mutationFn: (document: KnowledgeDocument) => knowledgeApi.reprocess(collection.id, document.id),
    onSuccess: () => {
      message.success("Reading it again");
      refresh();
    },
    onError: (error: Error) => message.error(error.message),
  });
  const remove = useMutation({
    mutationFn: (document: KnowledgeDocument) =>
      knowledgeApi.removeDocument(collection.id, document.id),
    onSuccess: () => {
      message.success("Removed from the collection — the file stays in Files");
      refresh();
    },
    onError: (error: Error) => message.error(error.message),
  });
  const rename = useMutation({
    mutationFn: ({ document, name }: { document: KnowledgeDocument; name: string }) =>
      filesApi.update(document.file.id!, { name }),
    onSuccess: () => {
      message.success("Renamed");
      setRenaming(null);
      refresh();
    },
    onError: (error: Error) => message.error(error.message),
  });
  const move = useMutation({
    mutationFn: async ({ document, to }: { document: KnowledgeDocument; to: { id: string; name: string } }) => {
      await knowledgeApi.moveDocument(collection.id, document.id, to.id);
      return to;
    },
    onMutate: () => setConflict(null),
    onSuccess: (to) => {
      message.success(`Moved to ${to.name} — ready to ask there`);
      setMoving(null);
      refresh();
    },
    onError: (error: Error, { to }) => {
      if (error instanceof ApiError && error.status === 409) {
        const details = error.details as { collection_id?: string; document_id?: string };
        setConflict({ text: error.message, collectionId: details.collection_id ?? to.id, name: to.name });
      } else message.error(error.message);
    },
  });
  const startMove = (document: KnowledgeDocument | null) => {
    setConflict(null);
    setMoving(document);
  };
  return { reprocess, remove, rename, renaming, setRenaming, move, moving, setMoving: startMove, conflict, setConflict };
}
