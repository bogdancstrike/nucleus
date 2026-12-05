import type { Citation } from "@/api/knowledge";

/**
 * The passages an answer cites, under it: the number, the file and page, and
 * the quoted words — and, when several collections were asked, which one. Each card opens the file at that page with the passage
 * marked, so checking a claim is one press.
 */
export function SourceList({
  citations,
  onCite,
  collectionName,
}: {
  citations: Citation[];
  onCite: (citation: Citation) => void;
  /** Given when the answer drew on several collections: each card says which. */
  collectionName?: (id: string) => string | undefined;
}) {
  if (!citations.length) return null;
  return (
    <div className="nx-kn-sources" aria-label="Sources">
      {citations.map((citation) => (
        <button
          key={citation.n}
          type="button"
          className="nx-kn-source"
          onClick={() => onCite(citation)}
          data-testid="answer-source"
        >
          <span className="nx-kn-source-n">{citation.n}</span>
          <span className="nx-kn-source-body">
            <span className="nx-kn-source-file">
              {citation.file_name}
              {citation.page ? <span className="nx-kn-source-page"> · p. {citation.page}</span> : null}
            </span>
            {collectionName && citation.collection_id && (
              <span className="nx-kn-source-collection" data-testid="answer-source-collection">
                {collectionName(citation.collection_id) ?? "Another collection"}
              </span>
            )}
            {citation.heading && <span className="nx-kn-source-heading">{citation.heading}</span>}
            <span className="nx-kn-source-quote">{citation.quote}</span>
            <span className="nx-kn-source-open">
              {citation.page ? `Open at page ${citation.page}` : "Open the passage"}
            </span>
          </span>
        </button>
      ))}
    </div>
  );
}
