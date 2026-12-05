/** Formatting shared by the records-analytics pages. */

import { formatMoney } from "@/framework/display/formats";

export function money(value: number | null | undefined, currency = "EUR"): string {
  return formatMoney(value, currency, { compact: true });
}
