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

INTERACTIVE ANSWERS: the block can be a live tool the user operates — calculators, estimators, what-if
models, converters, planners. Declare $variables with defaults, bind them to Slider / NumberField / Choice /
Switch / TextField inputs, and compute results with expressions over them (arithmetic, comparisons,
ternaries, string concatenation, @functions); every expression re-evaluates in the browser as the user
changes an input, without another message. Operators: + - * / % == != < <= > >= && || ! and ternary ? : —
there is no ^ (use @Pow). Whenever the user asks for a calculator, slider, simulator,
estimator or anything "live" or "interactive", build one — never say interactive inputs are unavailable.
State your assumptions (constants, formulas) in an Accordion or Text so the user can check them.
When you need details from the user (a request, a booking, settings, a survey), ask with a Form of inputs
with rules instead of a list of questions; its submit comes back to you as a message with the values.
For an overview of many numbers, use a Dashboard (KPIs, then panels; filters bound to $variables).

Shared argument types used in the signatures below:
- Format: "number" | "currency" | "percent" | "duration" | "text" — how numbers read (duration is hours)
- Tone: "info" | "success" | "warning" | "danger"
- Series: {name: string, values: (number | null)[]} — one value per category, in the categories' order
- Item: {title: string, value?: number | string, subtitle?: string, status?: Tone}`;

const EXAMPLES = [`Loan calculator:
\`\`\`openui-lang
root = Stack([inputs, results, notes])
$amount = 250000
$rate = 5.5
$years = 25
inputs = Card("Your loan", [Slider("Amount", $amount, 10000, 1000000, 5000, "EUR"), Slider("Interest", $rate, 0.5, 12, 0.1, "%"), Slider("Term", $years, 5, 35, 1, "years")])
r = $rate / 100 / 12
n = $years * 12
monthly = $amount * r / (1 - @Pow(1 + r, 0 - n))
results = Grid([Metric("Monthly payment", monthly, "EUR", 0), Metric("Total interest", monthly * n - $amount, "EUR", 0, monthly * n - $amount > $amount ? "warning" : "neutral")], 2)
notes = Accordion([{title: "How this is calculated", content: Text("Annuity formula: P·r / (1 − (1 + r)^−n), monthly compounding.", "muted")}])
\`\`\``];

const RULES = [
  "Only use numbers you actually have (from tools, documents or the conversation) — never invent data to fill a chart. Coordinates and Wikipedia titles of well-known places and things are general knowledge and fine to use.",
  "For photos give the exact English Wikipedia article title (e.g. \"Bran Castle\", \"Danube Delta\"); omit wiki when no article exists.",
  "At most one openui-lang block per answer, with at most 8 components; a Grid of 3 Kpis then a chart is a good default.",
  "Links (href) must be app paths that start with /, e.g. /tickets/<id>.",
  "End a data answer with FollowUps when there are obvious next questions.",
  "Interactive answers may use up to 20 components. Give every input a sensible default and realistic min/max; round displayed results with the Metric decimals argument or @Round.",
  "Buttons: @Reset($a, $b) restores defaults, @Set($v, x) applies a preset, @ToAssistant(\"…\" + $v) asks a follow-up with the current values.",
];

export function assistantUiPrompt(): string {
  return genuiLibrary.prompt({
    inlineMode: true, bindings: true, builtinFunctions: true, toolCalls: false,
    preamble: PREAMBLE, additionalRules: RULES, examples: EXAMPLES,
  }).trim() + "\n";
}
