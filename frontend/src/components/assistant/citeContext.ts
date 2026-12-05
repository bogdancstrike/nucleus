/**
 * How an answer draws its numbered citations.
 *
 * A grounded answer marks each claim `[n]`. Outside a provider the marker stays
 * text; inside one — Ask your documents — `Markdown` hands each `n` to the
 * provider, which draws a button that opens the cited passage. The answer
 * itself still goes through `RichAnswer`, so its charts and cards look as they
 * do in the assistant.
 */
import { createContext, type ReactNode } from "react";

export const CiteContext = createContext<((n: number) => ReactNode) | null>(null);
