import { Button, Skeleton, Typography } from "antd";
import { PlusOutlined } from "@ant-design/icons";

import type { Collection } from "@/api/knowledge";
import { EmptyState } from "@/components/EmptyState";
import { KnIcon } from "@/components/icons/KnIcon";

import { SCOPE_LABEL } from "../model";
import type { DocumentsPageData } from "../useDocumentsPage";

const { Text } = Typography;

/** What the page is for, in the three steps it takes. */
const STEPS = [
  { title: "Make a collection", text: "A set of files with one audience — a policy library, a product's manuals, one customer's contracts." },
  { title: "Add its files", text: "PDFs, Office files and text. Each is read, split into passages and indexed; you can watch it happen." },
  { title: "Ask in plain words", text: "Answers come only from those files, and every claim links to the page and passage it came from." },
];

function CollectionCard({ item, onOpen }: { item: Collection; onOpen: (status?: string) => void }) {
  const { documents, ready, pending, failed } = item.counts;
  return (
    <li className="nx-kn-card" data-testid="library-card">
      <button type="button" className="nx-kn-card-main" onClick={() => onOpen()}>
        <span className="nx-kn-head-mark" style={{ background: item.color }}>
          <KnIcon name="documents" size={16} />
        </span>
        <span className="nx-kn-card-text">
          <Text strong ellipsis>{item.name}</Text>
          <Text type="secondary" ellipsis>{item.description || SCOPE_LABEL[item.scope]}</Text>
        </span>
      </button>
      <div className="nx-kn-card-counts">
        <span>{ready} of {documents} ready</span>
        {pending > 0 && <span className="is-reading">{pending} being read</span>}
        {failed > 0 && (
          <button type="button" className="is-failed" onClick={() => onOpen("failed")} data-testid="library-card-failed">
            {failed} failed
          </button>
        )}
      </div>
    </li>
  );
}

/**
 * The page with no collection chosen: what Ask your documents does, the
 * collections as cards — each with how many of its files are ready, still
 * being read, or failed (which opens straight on the failures) — and the way to
 * make the first one when there are none.
 */
export function LibraryOverview({ page }: { page: DocumentsPageData }) {
  const { list, collections, select, setModal, canCreate } = page;
  return (
    <div className="nx-kn-library" data-testid="library-overview">
      <ol className="nx-kn-intro" aria-label="How it works">
        {STEPS.map((step, index) => (
          <li key={step.title}>
            <span className="nx-kn-intro-n">{index + 1}</span>
            <Text strong>{step.title}</Text>
            <Text type="secondary">{step.text}</Text>
          </li>
        ))}
      </ol>
      {list.isLoading && <Skeleton active paragraph={{ rows: 4 }} />}
      {!list.isLoading && !collections.length && (
        <EmptyState
          title="No collections yet"
          hint={canCreate ? "Make the first one, then drop in the files people ask about." : "Nobody has shared a collection with you yet."}
          action={canCreate && (
            <Button type="primary" icon={<PlusOutlined />} onClick={() => setModal("create")}>New collection</Button>
          )}
        />
      )}
      {collections.length > 0 && (
        <>
          <h3 className="nx-kn-library-title">Your collections</h3>
          <ul className="nx-kn-cards">
            {collections.map((item) => (
              <CollectionCard key={item.id} item={item} onOpen={(status) => select(item.id, undefined, status)} />
            ))}
          </ul>
        </>
      )}
    </div>
  );
}
