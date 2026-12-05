import type { StoredFile } from "@/api/files";
import { PageHeader } from "@/components/PageHeader";
import { FileTable } from "@/pages/FilesPage/FileTable";
import type { FilesPageModel } from "@/pages/FilesPage/useFilesPage";

import { PreviewStage } from "./PreviewStage";

const ago = (days: number) => new Date(Date.now() - days * 86_400_000).toISOString();
const file = (id: string, name: string, extension: string, kind: string, size: number, owner: string, days: number) => ({
  id, name, extension, mime_type: null, kind, size_bytes: size, checksum: null, folder_id: "sales", status: "READY", version: 1,
  download_count: 3, preview_text: null, owner, created_at: ago(days), last_accessed_at: ago(days / 2),
}) as StoredFile;
const FILES = [
  file("1", "Q4 board pack.pdf", "pdf", "DOCUMENT", 2_400_000, "Mara Manager", 1),
  file("2", "Pipeline export.xlsx", "xlsx", "SPREADSHEET", 310_000, "Otto Operator", 3),
  file("3", "Lyon hub.jpg", "jpg", "IMAGE", 1_100_000, "Lars Holm", 6),
  file("4", "Northwind framework agreement.pdf", "pdf", "DOCUMENT", 860_000, "Ada Administrator", 40),
];

/** Files: the real file table, with sample files in a folder. */
export default function FilesPreview() {
  const noop = () => undefined;
  const mutation = { mutate: noop, mutateAsync: () => Promise.resolve(), isPending: false };
  const m = {
    modal: { confirm: noop }, previewing: null, setPreviewing: noop, setRenaming: noop, ticked: [], setTicked: noop, term: "",
    files: { isLoading: false, data: { items: FILES, total: FILES.length, page_size: 50 } }, download: mutation, remove: mutation, canManage: true,
  } as unknown as FilesPageModel;
  return (
    <PreviewStage>
      <PageHeader title="Files" subtitle="Sales · 4 files" />
      <FileTable m={m} />
    </PreviewStage>
  );
}
