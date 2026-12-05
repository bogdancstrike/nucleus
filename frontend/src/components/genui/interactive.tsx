/**
 * The interactive half of the assistant's generative UI: live values computed
 * from `$variables`, containers, and buttons (the inputs are in `inputs.tsx`,
 * forms in `forms.tsx`).
 *
 * OpenUI Lang re-evaluates every expression that reads a `$variable` when it
 * changes, so a calculator is a few inputs plus Metrics whose values are
 * expressions — `vram = $users * $ctx * 0.00013 + 54` — and it recomputes in
 * the browser as a slider moves, without asking the model again. Inputs take
 * their value through `reactive(...)`, read and write it with `useStateField`;
 * buttons run actions (`@Set`, `@Reset`, `@ToAssistant`, …) through the
 * renderer. Nothing here reaches the network: a button that asks the model
 * goes through the chat like any question.
 */
import { Button as AntButton, Collapse, Tabs as AntTabs } from "antd";
import { action, defineComponent, useTriggerAction } from "@openuidev/react-lang";
import { z } from "zod/v4";

import { formatValue } from "@/components/insights/spec";

const unit = z.string().optional().describe("shown after the number, e.g. GB, users, %");
const toneSchema = z.enum(["neutral", "info", "success", "warning", "danger"]).optional();

export const live = [
  defineComponent({
    name: "Metric", description: "A live result, usually an expression over $variables; tone colours it (e.g. danger when over a limit).",
    props: z.object({ label: z.string(), value: z.union([z.number(), z.string()]).nullable(), unit, decimals: z.number().optional(),
      tone: toneSchema, hint: z.string().optional() }),
    component: ({ props }) => {
      const shown = typeof props.value === "number"
        ? props.value.toLocaleString(undefined, { maximumFractionDigits: props.decimals ?? 1, minimumFractionDigits: 0 })
        : props.value ?? "—";
      return (
        <div className={`nx-genui-metric is-${props.tone ?? "neutral"}`} data-testid="genui-metric">
          <span className="nx-genui-metric-label">{props.label}</span>
          <span className="nx-genui-metric-value">{shown}{props.unit && <small> {props.unit}</small>}</span>
          {props.hint && <span className="nx-genui-metric-hint">{props.hint}</span>}
        </div>
      );
    },
  }),
  defineComponent({
    name: "Text", description: "A line of text; may be an expression (\"Fits: \" + $x). variant: body, muted or heading.",
    props: z.object({ text: z.union([z.string(), z.number()]), variant: z.enum(["body", "muted", "heading"]).optional() }),
    component: ({ props }) => <p className={`nx-genui-text is-${props.variant ?? "body"}`}>{String(props.text)}</p>,
  }),
  defineComponent({
    name: "Meter", description: "A live bar from 0 to max (e.g. memory used of capacity); turns amber past 80% and red past 100%.",
    props: z.object({ label: z.string(), value: z.number(), max: z.number(), unit }),
    component: ({ props }) => {
      const share = props.max > 0 ? props.value / props.max : 0;
      const tone = share > 1 ? "danger" : share > 0.8 ? "warning" : "success";
      return (
        <div className={`nx-genui-meter is-${tone}`} data-testid="genui-meter">
          <span className="nx-genui-field-head"><span>{props.label}</span>
            <strong>{formatValue(props.value, "number", true)} / {formatValue(props.max, "number", true)}{props.unit ? ` ${props.unit}` : ""}</strong></span>
          <span className="nx-genui-meter-track" role="meter" aria-valuenow={props.value} aria-valuemin={0} aria-valuemax={props.max} aria-label={props.label}>
            <i style={{ width: `${Math.min(100, Math.max(0, share * 100))}%` }} />
          </span>
        </div>
      );
    },
  }),
];

export const containers = [
  defineComponent({
    name: "Card", description: "A titled panel grouping children (a calculator's inputs, a section of results).",
    props: z.object({ title: z.string(), children: z.array(z.any()), subtitle: z.string().optional() }),
    component: ({ props, renderNode }) => (
      <section className="nx-genui-card">
        <header><strong>{props.title}</strong>{props.subtitle && <span>{props.subtitle}</span>}</header>
        <div className="nx-genui-card-body">{renderNode(props.children)}</div>
      </section>
    ),
  }),
  defineComponent({
    name: "Tabs", description: "Alternative views, one tab each: [{label, content}].",
    props: z.object({ items: z.array(z.object({ label: z.string(), content: z.any() })) }),
    component: ({ props, renderNode }) => (
      <AntTabs size="small" items={props.items.map((t, i) => ({ key: String(i), label: t.label, children: renderNode(t.content) }))} />
    ),
  }),
  defineComponent({
    name: "Accordion", description: "Sections the user expands: [{title, content}] — details, FAQs, assumptions.",
    props: z.object({ items: z.array(z.object({ title: z.string(), content: z.any() })) }),
    component: ({ props, renderNode }) => (
      <Collapse size="small" items={props.items.map((t, i) => ({ key: String(i), label: t.title, children: renderNode(t.content) }))} />
    ),
  }),
  defineComponent({
    name: "Button", description: "Runs an action: @Set($v, x), @Reset($a, $b), @ToAssistant(\"question\"), or Action([...]) for several.",
    props: z.object({ label: z.string(), action: action().optional(), variant: z.enum(["primary", "default", "text"]).optional() }),
    component: function GenButton({ props }) {
      const trigger = useTriggerAction();
      return (
        <AntButton size="small" type={props.variant ?? "default"} onClick={() => void trigger(props.label, undefined, props.action)}>
          {props.label}
        </AntButton>
      );
    },
  }),
  defineComponent({
    name: "Buttons", description: "A row of Buttons.",
    props: z.object({ children: z.array(z.any()) }),
    component: ({ props, renderNode }) => <div className="nx-genui-buttons">{renderNode(props.children)}</div>,
  }),
];
