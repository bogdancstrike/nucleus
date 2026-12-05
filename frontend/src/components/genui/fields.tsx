/**
 * What every generated input shares: the labelled frame, the state name, and
 * validation. Inside a `Form`, an input registers its rules (`required`,
 * `minLength`, `max`, `email`, … — OpenUI's built-in validators) with the
 * form's validation context, shows its error under the field, and clears it
 * as soon as the value is fixed. Outside a form the rules are simply unused.
 */
import { parseStructuredRules, useFormValidation } from "@openuidev/react-lang";
import { useEffect, useRef, type ReactNode } from "react";
import { z } from "zod/v4";

export const rules = z.object({
  required: z.boolean().optional(), minLength: z.number().optional(), maxLength: z.number().optional(),
  min: z.number().optional(), max: z.number().optional(), email: z.boolean().optional(), pattern: z.string().optional(),
}).optional().describe("validation inside a Form, e.g. {required: true, minLength: 3}");

export const fieldName = (label: string) => label.toLowerCase().replace(/[^a-z0-9]+/g, "_").replace(/^_|_$/g, "").slice(0, 40) || "field";

/** Register this field's rules with the enclosing Form; returns its current error. */
export function useFieldRules(name: string, raw: z.infer<typeof rules>, value: unknown): string | undefined {
  const form = useFormValidation();
  const current = useRef(value);
  current.current = value;
  const key = JSON.stringify(raw ?? {});
  useEffect(() => {
    if (!form) return;
    const parsed = parseStructuredRules(JSON.parse(key) as Record<string, unknown>);
    if (!parsed.length) return;
    form.registerField(name, parsed, () => current.current);
    return () => form.unregisterField(name);
    // `form` is a fresh object each render of the Form; the field registers once per name and rule set.
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [name, key]);
  const error = form?.getFieldError(name);
  useEffect(() => {
    if (error && form) form.validateField(name, value, parseStructuredRules(JSON.parse(key) as Record<string, unknown>));
    // Re-check only when the value changes, so a fixed field clears its message.
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [value]);
  return error;
}

export function Field({ label, children, value, error, hint }: { label: string; children: ReactNode; value?: ReactNode; error?: string; hint?: string }) {
  return (
    <label className={`nx-genui-field${error ? " has-error" : ""}`}>
      <span className="nx-genui-field-head"><span>{label}</span>{value !== undefined && <strong>{value}</strong>}</span>
      {children}
      {error ? <span className="nx-genui-field-error" role="alert">{error}</span> : hint && <span className="nx-genui-field-hint">{hint}</span>}
    </label>
  );
}
