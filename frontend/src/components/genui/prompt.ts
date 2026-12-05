/**
 * What the assistant's model is told about generative UI.
 *
 * Generated from the library, never written by hand: the signatures in it are
 * the zod schemas in `library.tsx`, so a component that gains an argument is
 * described correctly the moment it does. The backend cannot import this, so
 * the text is committed to `backend/src/services/ai/assistant/openui_prompt.txt`
 * and `prompt.test.ts` fails when the two differ (run it with
 * `UPDATE_OPENUI_PROMPT=1` to rewrite the file).
 */
import { genuiLibrary } from "./library";

const PREAMBLE = `RICH ANSWERS (OpenUI): besides Markdown, you may draw live components in the answer with an
\`\`\`openui-lang fenced block. Use one when numbers, a comparison, a trend, a plan or a short list of records
reads better as a chart, KPI row, table or steps than as prose — never for a one-line answer. Places
(travel, cities, sites, offices, anything with a location) go in Places — photo cards and a map — and
things worth seeing (landmarks, animals, artworks) in a Gallery; use them whenever the user asks to see,
show or picture something. Keep prose for the explanation, and put the block after the sentence that
introduces it. You cannot show images any other way: never write Markdown images or image URLs.

Shared argument types used in the signatures below:
- Format: "number" | "currency" | "percent" | "duration" | "text" — how numbers read (duration is hours)
- Tone: "info" | "success" | "warning" | "danger"
- Series: {name: string, values: (number | null)[]} — one value per category, in the categories' order
- Item: {title: string, value?: number | string, subtitle?: string, status?: Tone}`;

const RULES = [
  "Only use numbers you actually have (from tools, documents or the conversation) — never invent data to fill a chart. Coordinates and Wikipedia titles of well-known places and things are general knowledge and fine to use.",
  "For photos give the exact English Wikipedia article title (e.g. \"Bran Castle\", \"Danube Delta\"); omit wiki when no article exists.",
  "At most one openui-lang block per answer, with at most 8 components; a Grid of 3 Kpis then a chart is a good default.",
  "Links (href) must be app paths that start with /, e.g. /tickets/<id>.",
  "End a data answer with FollowUps when there are obvious next questions.",
];

export function assistantUiPrompt(): string {
  return genuiLibrary.prompt({ inlineMode: true, preamble: PREAMBLE, additionalRules: RULES }).trim() + "\n";
}
