/**
 * `@` functions the assistant's programs may call besides OpenUI's built-ins
 * (@Sum, @Round, @Filter, …): formatting and small maths for calculators.
 * Pure and synchronous, as OpenUI requires; bad arguments make the call null.
 */
import { defineFunction } from "@openuidev/react-lang";
import { z } from "zod/v4";

import { formatValue } from "@/components/insights/spec";

export const genuiFunctions = [
  defineFunction({
    name: "Format", description: "A number as text: format is number, currency, percent, duration (hours) or bytes (from GB).",
    params: z.object({ value: z.number(), format: z.enum(["number", "currency", "percent", "duration", "bytes"]).default("number") }),
    returns: z.string(),
    fn: ({ value, format }) => (format === "bytes" ? bytes(value) : formatValue(value, format, true)),
  }),
  defineFunction({
    name: "Clamp", description: "value kept between min and max.",
    params: z.object({ value: z.number(), min: z.number(), max: z.number() }),
    returns: z.number(),
    fn: ({ value, min, max }) => Math.min(max, Math.max(min, value)),
  }),
  defineFunction({
    name: "Pow", description: "base raised to exponent (the language has no ^ operator).",
    params: z.object({ base: z.number(), exponent: z.number() }),
    returns: z.number(),
    fn: ({ base, exponent }) => base ** exponent,
  }),
  defineFunction({
    name: "Percent", description: "part / total as a percentage number (0-100+).",
    params: z.object({ part: z.number(), total: z.number() }),
    returns: z.number(),
    fn: ({ part, total }) => (total === 0 ? 0 : (part / total) * 100),
  }),
];

/** GB as the largest unit that reads well. */
export function bytes(gb: number): string {
  if (!Number.isFinite(gb)) return "—";
  if (Math.abs(gb) >= 1024) return `${(gb / 1024).toFixed(2)} TB`;
  if (Math.abs(gb) >= 1) return `${gb.toFixed(1)} GB`;
  return `${(gb * 1024).toFixed(0)} MB`;
}
