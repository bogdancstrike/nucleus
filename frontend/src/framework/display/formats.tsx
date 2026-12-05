import { Tooltip } from "antd";

import { formatDate, formatDateTime, formatNumber } from "@/lib/formats";
import { absoluteTime, parseInstant, relativeTime } from "@/lib/time";

const SYMBOLS: Record<string, string> = { EUR: "€", USD: "$", GBP: "£" };

/**
 * An amount of money as text, in the reader's number format.
 *
 * `compact` shortens large amounts for tiles and charts — €12k, €1.4M — and
 * leaves amounts under ten thousand exact. A currency without a symbol is
 * written after the amount: `1,200 CHF`.
 */
export function formatMoney(value: number | null | undefined, currency = "EUR", { compact = false }: { compact?: boolean } = {}): string {
  const amount = Number(value ?? 0);
  const symbol = SYMBOLS[currency];
  let digits: string;
  if (compact && Math.abs(amount) >= 1_000_000) digits = `${(amount / 1_000_000).toFixed(Math.abs(amount) >= 10_000_000 ? 0 : 1)}M`;
  else if (compact && Math.abs(amount) >= 10_000) digits = `${Math.round(amount / 1000)}k`;
  else digits = formatNumber(Math.round(amount));
  return symbol ? `${symbol}${digits}` : `${digits} ${currency}`;
}

/** Money, tabular, with the exact amount on hover when it is shortened. */
export function Money({ value, currency = "EUR", compact = false }: { value: number | null | undefined; currency?: string; compact?: boolean }) {
  const text = <span className="nu-num">{formatMoney(value, currency, { compact })}</span>;
  return compact ? <Tooltip title={formatMoney(value, currency)}>{text}</Tooltip> : text;
}

/** A number in the reader's format: `<NumberValue value={0.42} percent />` is 42%. */
export function NumberValue({ value, percent = false, digits, empty = "—" }: { value: number | null | undefined; percent?: boolean; digits?: number; empty?: string }) {
  if (value === null || value === undefined || Number.isNaN(value)) return <span className="nu-num">{empty}</span>;
  const options: Intl.NumberFormatOptions = percent
    ? { style: "percent", maximumFractionDigits: digits ?? 0 }
    : digits !== undefined
      ? { minimumFractionDigits: digits, maximumFractionDigits: digits }
      : {};
  return <span className="nu-num">{formatNumber(value, options)}</span>;
}

/**
 * A moment, in the reader's date format: `date` (the day), `datetime`, or
 * `relative` ("3 hours ago") with the exact time on hover.
 */
export function DateValue({ value, mode = "date", empty = "—" }: { value: string | Date | null | undefined; mode?: "date" | "datetime" | "relative"; empty?: string }) {
  const date = value instanceof Date ? value : parseInstant(value ?? null);
  if (!date) return <span>{empty}</span>;
  const iso = date.toISOString();
  if (mode === "relative") {
    return (
      <Tooltip title={absoluteTime(iso)}>
        <time dateTime={iso}>{relativeTime(iso)}</time>
      </Tooltip>
    );
  }
  return <time dateTime={iso}>{mode === "datetime" ? formatDateTime(date) : formatDate(date)}</time>;
}
