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
  narrowedTo,
}: {
  turn: Answer;
  onCite: (citation: Citation) => void;
  /** Set when several collections were asked and the answer came from this one alone. */
  narrowedTo?: string;
}) {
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
        {narrowedTo && (
          <p className="nx-kn-scope-note" data-testid="answer-narrowed">
            Answered from {narrowedTo} only: this server does not yet answer from several
            collections at once.
          </p>
        )}
        <CiteContext.Provider value={cite}>
          <RichAnswer text={turn.answer} stateKey={turn.id} />
        </CiteContext.Provider>
        <SourceList citations={turn.citations} onCite={onCite} />
      </div>
    </div>
  );
}
