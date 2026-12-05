import { useCallback } from "react";

import type { Answer, Citation } from "@/api/knowledge";
import { CiteContext } from "@/components/assistant/citeContext";
import { RichAnswer } from "@/components/genui/RichAnswer";

import { SourceList } from "./SourceList";

/**
 * One question and its answer (§44).
 *
 * The answer goes through `RichAnswer`, as the assistant's do, so a table or a
 * chart the model writes is drawn rather than shown as code. Its `[n]` markers
 * become buttons that open the cited passage at its page; the same sources are
 * listed underneath with their quotes, so a reader can check a claim without
 * hunting for the number in the text.
 */
export function AnswerTurn({
  turn,
  onCite,
  collectionName,
}: {
  turn: Answer;
  onCite: (citation: Citation) => void;
  /** A collection's name, to say where each source came from when several were asked. */
  collectionName?: (id: string) => string | undefined;
}) {
  const several = (turn.collection_ids?.length ?? 1) > 1;
  const cite = useCallback(
    (n: number) => {
      const citation = turn.citations.find((item) => item.n === n);
      if (!citation) return `[${n}]`;
      return (
        <button
          type="button"
          className="nx-kn-cite"
          onClick={() => onCite(citation)}
          aria-label={`Source ${n}: ${citation.file_name}${citation.page ? `, page ${citation.page}` : ""}`}
          data-testid="answer-cite"
        >
          {n}
        </button>
      );
    },
    [turn.citations, onCite],
  );
  return (
    <div className="nx-kn-turn" data-testid="answer">
      <div className="nx-kn-q">{turn.question}</div>
      <div className={`nx-kn-a${turn.status === "NO_ANSWER" ? " nx-kn-a--none" : ""}`}>
        <CiteContext.Provider value={cite}>
          <RichAnswer text={turn.answer} stateKey={turn.id} />
        </CiteContext.Provider>
        <SourceList citations={turn.citations} onCite={onCite} collectionName={several ? collectionName : undefined} />
      </div>
    </div>
  );
}
