/**
 * Forms and dashboards for the assistant's generative UI.
 *
 * `Form` gives its inputs a form name (so their values are one payload) and a
 * validation context (so `rules` are checked); submitting validates every
 * field, and when all pass sends the form through the block's action — by
 * default back to the chat as a message listing what was filled in
 * (`GenUiBlock.routeAction`). It is sent once: the button then says so.
 *
 * `Dashboard` is a layout, not a data source: a title, an optional filter bar
 * (inputs bound to `$variables`, so every panel reading them updates), a KPI
 * row and a grid of panels.
 */
import { Button as AntButton } from "antd";
import { FormNameContext, FormValidationContext, action, defineComponent, useCreateFormValidation, useTriggerAction } from "@openuidev/react-lang";
import { useState } from "react";
import { z } from "zod/v4";

export const forms = [
  defineComponent({
    name: "Form", description: "Fields the user fills in and submits (inputs with rules); never nest a Form in a Form. Submit sends the values to you unless action says otherwise.",
    props: z.object({ name: z.string(), fields: z.array(z.any()), submit: z.string().optional(), action: action().optional(), title: z.string().optional() }),
    component: function Form({ props, renderNode }) {
      const validation = useCreateFormValidation();
      const trigger = useTriggerAction();
      const [sent, setSent] = useState(false);
      const label = props.submit ?? "Submit";
      return (
        <FormNameContext.Provider value={props.name}>
          <FormValidationContext.Provider value={validation}>
            <form className="nx-genui-form" data-testid="genui-form" noValidate onSubmit={(event) => {
              event.preventDefault();
              if (sent || !validation.validateForm()) return;
              setSent(true);
              void trigger(label, props.name, props.action ?? { type: "continue_conversation" });
            }}>
              {props.title && <strong className="nx-genui-form-title">{props.title}</strong>}
              <div className="nx-genui-form-fields">{renderNode(props.fields)}</div>
              <div className="nx-genui-buttons">
                <AntButton htmlType="submit" type="primary" size="small" disabled={sent}>{sent ? "Sent" : label}</AntButton>
              </div>
            </form>
          </FormValidationContext.Provider>
        </FormNameContext.Provider>
      );
    },
  }),
  defineComponent({
    name: "Dashboard", description: "A dashboard page: title, optional filters (inputs bound to $variables), a KPI row and panels (charts, tables, maps) two to a row.",
    props: z.object({ title: z.string(), kpis: z.array(z.any()), panels: z.array(z.any()), filters: z.array(z.any()).optional(), subtitle: z.string().optional() }),
    component: ({ props, renderNode }) => (
      <section className="nx-genui-dashboard" data-testid="genui-dashboard">
        <header className="nx-genui-dashboard-head">
          <div><strong>{props.title}</strong>{props.subtitle && <span>{props.subtitle}</span>}</div>
          {props.filters && props.filters.length > 0 && <div className="nx-genui-dashboard-filters">{renderNode(props.filters)}</div>}
        </header>
        <div className="nx-genui-grid" style={{ ["--cols" as string]: Math.min(4, Math.max(1, props.kpis.length || 1)) }}>{renderNode(props.kpis)}</div>
        <div className="nx-genui-grid" style={{ ["--cols" as string]: 2 }}>{renderNode(props.panels)}</div>
      </section>
    ),
  }),
];

/** One field's value as text, or null when there is nothing worth sending. */
function shown(raw: unknown): string | null {
  const value: unknown = raw && typeof raw === "object" && !Array.isArray(raw) && "value" in raw ? (raw).value : raw;
  if (value === undefined || value === null || value === "") return null;
  if (Array.isArray(value)) return value.length ? value.map(String).join(", ") : null;
  if (typeof value === "boolean") return value ? "yes" : "no";
  if (typeof value === "number" || typeof value === "string" || typeof value === "bigint") return String(value);
  return JSON.stringify(value) ?? null;
}

/** A submitted form as the message the chat receives: the button's label, then each field filled in. */
export function describeForm(label: string, formState: Record<string, unknown> | undefined): string {
  const lines: string[] = [];
  for (const fields of Object.values(formState ?? {})) {
    if (!fields || typeof fields !== "object" || Array.isArray(fields)) continue;
    for (const [name, raw] of Object.entries(fields as Record<string, unknown>)) {
      const text = shown(raw);
      if (text !== null) lines.push(`- ${name.replace(/_/g, " ")}: ${text}`);
    }
  }
  return lines.length ? `${label}\n${lines.join("\n")}` : label;
}
