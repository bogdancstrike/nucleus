/**
 * Generated inputs. Each keeps its value through `useStateField`: bound to a
 * `$variable` (`Slider("Users", $users, 1, 64)`) every expression reading it
 * re-evaluates as it moves; inside a `Form` it is one of the form's fields
 * and travels with the submit. `rules` validate inside a Form (`fields.tsx`).
 */
import { Checkbox as AntCheckbox, DatePicker, Input, InputNumber, Segmented, Select, Slider as AntSlider, Switch as AntSwitch } from "antd";
import { defineComponent, reactive, useStateField } from "@openuidev/react-lang";
import dayjs from "dayjs";
import { z } from "zod/v4";

import { Field, fieldName, rules, useFieldRules } from "./fields";

const unit = z.string().optional().describe("shown after the number, e.g. GB, users, %");
const options = z.array(z.union([z.string(), z.object({ value: z.string(), label: z.string() })]));
const hint = z.string().optional();
const asOptions = (raw: z.infer<typeof options>) => raw.map((o) => (typeof o === "string" ? { value: o, label: o } : o));

const numberProps = z.object({ label: z.string(), value: reactive(z.number().optional()), min: z.number(), max: z.number(),
  step: z.number().optional(), unit, rules });

export const inputs = [
  defineComponent({
    name: "Slider", description: "A number the user drags between min and max; bind value to a $variable.",
    props: numberProps,
    component: function Slider({ props }) {
      const field = useStateField(fieldName(props.label), props.value);
      const value = typeof field.value === "number" ? field.value : props.min;
      return (
        <Field label={props.label} value={`${value.toLocaleString()}${props.unit ? ` ${props.unit}` : ""}`}>
          <AntSlider min={props.min} max={props.max} step={props.step ?? 1} value={value} onChange={(v: number) => field.setValue(v)} ariaLabelForHandle={props.label} />
        </Field>
      );
    },
  }),
  defineComponent({
    name: "NumberField", description: "A number the user types; bind value to a $variable or use inside a Form.",
    props: numberProps.partial({ min: true, max: true }),
    component: function NumberField({ props }) {
      const name = fieldName(props.label);
      const field = useStateField(name, props.value);
      const error = useFieldRules(name, props.rules, field.value);
      return (
        <Field label={props.label} error={error}>
          <InputNumber className="nx-genui-fill" min={props.min} max={props.max} step={props.step ?? 1} value={field.value}
            addonAfter={props.unit} aria-label={props.label} status={error ? "error" : undefined}
            onChange={(v) => field.setValue((typeof v === "number" ? v : undefined))} />
        </Field>
      );
    },
  }),
  defineComponent({
    name: "Choice", description: "One option of a few (segmented when 4 or fewer, a dropdown otherwise).",
    props: z.object({ label: z.string(), options, value: reactive(z.string().optional()), rules }),
    component: function Choice({ props }) {
      const name = fieldName(props.label);
      const field = useStateField(name, props.value);
      const error = useFieldRules(name, props.rules, field.value);
      const items = asOptions(props.options);
      // A $variable may hold a number ("$ctx = 8") while options are text: compare as text, and keep a number a number.
      const current = field.value === undefined || field.value === null ? undefined : String(field.value);
      const set = (v: string) => field.setValue((typeof field.value === "number" && v.trim() !== "" && Number.isFinite(Number(v)) ? Number(v) : v) as string);
      return (
        <Field label={props.label} error={error}>
          {items.length <= 4 ? (
            <Segmented block options={items} value={current} onChange={(v) => set(String(v))} />
          ) : (
            <Select className="nx-genui-fill" options={items} value={current} aria-label={props.label}
              status={error ? "error" : undefined} onChange={(v: string) => set(v)} />
          )}
        </Field>
      );
    },
  }),
  defineComponent({
    name: "MultiChoice", description: "Several options at once (tags dropdown).",
    props: z.object({ label: z.string(), options, value: reactive(z.array(z.string()).optional()), rules }),
    component: function MultiChoice({ props }) {
      const name = fieldName(props.label);
      const field = useStateField(name, props.value);
      const error = useFieldRules(name, props.rules, field.value);
      return (
        <Field label={props.label} error={error}>
          <Select mode="multiple" className="nx-genui-fill" options={asOptions(props.options)} value={(field.value) ?? []}
            aria-label={props.label} onChange={(v: string[]) => field.setValue(v)} />
        </Field>
      );
    },
  }),
  defineComponent({
    name: "Switch", description: "On or off.",
    props: z.object({ label: z.string(), value: reactive(z.boolean().optional()) }),
    component: function SwitchField({ props }) {
      const field = useStateField(fieldName(props.label), props.value);
      return (
        <label className="nx-genui-switch">
          <AntSwitch size="small" checked={Boolean(field.value)} onChange={(v) => field.setValue(v)} aria-label={props.label} />
          <span>{props.label}</span>
        </label>
      );
    },
  }),
  defineComponent({
    name: "Checkbox", description: "A yes/no the user ticks, e.g. accepting terms; rules {required: true} makes it mandatory.",
    props: z.object({ label: z.string(), value: reactive(z.boolean().optional()), rules }),
    component: function CheckboxField({ props }) {
      const name = fieldName(props.label);
      const field = useStateField(name, props.value);
      const error = useFieldRules(name, props.rules, field.value ? true : undefined);
      return (
        <div className={`nx-genui-check${error ? " has-error" : ""}`}>
          <AntCheckbox checked={Boolean(field.value)} onChange={(e) => field.setValue(e.target.checked)}>{props.label}</AntCheckbox>
          {error && <span className="nx-genui-field-error" role="alert">{error}</span>}
        </div>
      );
    },
  }),
  defineComponent({
    name: "TextField", description: "Short free text (name, email, title); kind email or url checks the format.",
    props: z.object({ label: z.string(), value: reactive(z.string().optional()), placeholder: z.string().optional(), rules, hint }),
    component: function TextField({ props }) {
      const name = fieldName(props.label);
      const field = useStateField(name, props.value);
      const error = useFieldRules(name, props.rules, field.value);
      return (
        <Field label={props.label} error={error} hint={props.hint}>
          <Input value={(field.value) ?? ""} placeholder={props.placeholder} aria-label={props.label}
            status={error ? "error" : undefined} onChange={(e) => field.setValue(e.target.value)} />
        </Field>
      );
    },
  }),
  defineComponent({
    name: "TextArea", description: "Longer free text (a description, a message).",
    props: z.object({ label: z.string(), value: reactive(z.string().optional()), placeholder: z.string().optional(), rules, hint }),
    component: function TextArea({ props }) {
      const name = fieldName(props.label);
      const field = useStateField(name, props.value);
      const error = useFieldRules(name, props.rules, field.value);
      return (
        <Field label={props.label} error={error} hint={props.hint}>
          <Input.TextArea autoSize={{ minRows: 3, maxRows: 8 }} value={(field.value) ?? ""} placeholder={props.placeholder}
            aria-label={props.label} status={error ? "error" : undefined} onChange={(e) => field.setValue(e.target.value)} />
        </Field>
      );
    },
  }),
  defineComponent({
    name: "DateField", description: "A date (YYYY-MM-DD).",
    props: z.object({ label: z.string(), value: reactive(z.string().optional()), rules }),
    component: function DateField({ props }) {
      const name = fieldName(props.label);
      const field = useStateField(name, props.value);
      const error = useFieldRules(name, props.rules, field.value);
      const value = typeof field.value === "string" && field.value ? dayjs(field.value) : null;
      return (
        <Field label={props.label} error={error}>
          <DatePicker className="nx-genui-fill" value={value?.isValid() ? value : null} aria-label={props.label} status={error ? "error" : undefined}
            onChange={(d) => field.setValue(d ? d.format("YYYY-MM-DD") : "")} />
        </Field>
      );
    },
  }),
];
