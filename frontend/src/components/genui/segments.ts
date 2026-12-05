/**
 * An answer, cut into its prose and its generated-UI blocks.
 *
 * The model writes Markdown with at most a few ```openui-lang fences. A fence
 * that has not closed yet is the block being streamed — it is returned as a
 * `ui` segment with `open: true`, so the renderer can draw what has arrived
 * (OpenUI re-parses on every chunk) instead of showing raw code until the end.
 */
export type Segment = { kind: "text"; text: string } | { kind: "ui"; code: string; open: boolean };

const FENCE = /```openui-lang[^\n]*\n([\s\S]*?)(```|$)/g;

export function segments(answer: string): Segment[] {
  const out: Segment[] = [];
  let last = 0;
  for (const match of answer.matchAll(FENCE)) {
    if (match.index > last) out.push({ kind: "text", text: answer.slice(last, match.index) });
    out.push({ kind: "ui", code: match[1] ?? "", open: match[2] !== "```" });
    last = match.index + match[0].length;
  }
  if (last < answer.length) out.push({ kind: "text", text: answer.slice(last) });
  return out.filter((s) => s.kind === "ui" || s.text.trim());
}

/** The answer with its UI blocks replaced by a short note, for copying (the history the model is sent keeps the blocks). */
export function plainText(answer: string): string {
  return segments(answer).map((s) => (s.kind === "text" ? s.text : "[chart]\n")).join("").trim();
}
