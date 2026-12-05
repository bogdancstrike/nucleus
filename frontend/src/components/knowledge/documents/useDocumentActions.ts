import { useMutation } from "@tanstack/react-query";
import { App as AntApp } from "antd";
import { useState } from "react";

import { filesApi } from "@/api/files";
import { knowledgeApi, type CollectionDetail, type KnowledgeDocument } from "@/api/knowledge";

import { useRefreshCollection } from "./uploads";

/**
 * What can be done to a document already in the collection: read it again,
 * remove it, rename its file, or move it to another collection.
 *
 * A move is the file added to the other collection and then taken out of this
 * one — the endpoints there are — so the document is read again over there.
 */
export function useDocumentActions(collection: CollectionDetail) {
  const { message } = AntApp.useApp();
  const refresh = useRefreshCollection(collection.id);
  const [renaming, setRenaming] = useState<KnowledgeDocument | null>(null);
  const [moving, setMoving] = useState<KnowledgeDocument | null>(null);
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
      await knowledgeApi.addDocuments(to.id, [document.file.id!]);
      await knowledgeApi.removeDocument(collection.id, document.id);
      return to;
    },
    onSuccess: (to) => {
      message.success(`Moved to ${to.name} — it is being read there`);
      setMoving(null);
      refresh();
    },
    onError: (error: Error) => message.error(error.message),
  });
  return { reprocess, remove, rename, renaming, setRenaming, move, moving, setMoving };
}
