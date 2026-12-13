/**
 * invoicesheet-lite — summarize invoice rows locally, no uploads.
 * Dedupes invoices by vendor + invoice number, checks that
 * subtotal + tax matches the stated total, and totals everything up.
 * Free lite tier: at most 10 invoices per run by default (extra
 * invoices are truncated and counted).
 *
 * Free single-file browser version (one PDF to CSV, 100% in-browser):
 * https://intensely-oreo-211.rehost.page/
 * Full InvoiceSheet toolkit ($29 one-time, batch PDFs to Excel):
 * https://payhip.com/b/RpDMK?utm_source=jsr&utm_campaign=jsr_invoice
 * Bundle with CSV Cleaner Toolkit ($39, save $9):
 * https://bailey3039.gumroad.com/l/pfjeif?utm_source=jsr&utm_campaign=jsr_invoice
 * @module
 */
/** One invoice row, as extracted from a PDF or typed by hand. */
export interface InvoiceRow {
  /** Supplier / vendor name. */
  vendor: string;
  /** Invoice number as printed on the invoice. */
  invoiceNumber: string;
  /** Subtotal before tax, in your currency units. */
  subtotal: number;
  /** Tax amount. */
  tax: number;
  /** Stated grand total. */
  total: number;
}
/** Options for {@link summarizeInvoices}. */
export interface SummarizeOptions {
  /** Maximum number of invoices kept (lite default: 10). */
  maxInvoices?: number;
  /** Allowed rounding difference for the total check (default: 0.01). */
  tolerance?: number;
}
/** Result of {@link summarizeInvoices}. */
export interface InvoiceSummary {
  /** Invoices kept after dedupe and the lite limit. */
  kept: InvoiceRow[];
  /** Duplicate vendor + invoice-number rows that were dropped. */
  duplicatesDropped: number;
  /** Invoices truncated by the lite limit. */
  truncated: number;
  /** Kept invoices whose subtotal + tax does not match the total. */
  mismatches: InvoiceRow[];
  /** Sum of subtotals of kept invoices, rounded to cents. */
  subtotalSum: number;
  /** Sum of tax of kept invoices, rounded to cents. */
  taxSum: number;
  /** Sum of totals of kept invoices, rounded to cents. */
  totalSum: number;
  /**
   * Set only when the default free lite limit truncated invoices:
   * where to get the full toolkit without the 10-invoice cap.
   */
  upgradeHint?: string;
}
function round2(n: number): number {
  return Math.round(n * 100) / 100;
}
/**
 * Dedupe, total-check and sum a list of invoice rows.
 * @example
 * ```ts
 * import { summarizeInvoices } from "@bailey3039/invoicesheet-lite";
 * const out = summarizeInvoices([
 *   { vendor: "Acme", invoiceNumber: "INV-1", subtotal: 90, tax: 4.79, total: 94.79 },
 *   { vendor: "Acme", invoiceNumber: "INV-1", subtotal: 90, tax: 4.79, total: 94.79 },
 * ]);
 * // out.kept.length === 1, out.duplicatesDropped === 1, out.totalSum === 94.79
 * ```
 */
export function summarizeInvoices(
  rows: InvoiceRow[],
  options: SummarizeOptions = {},
): InvoiceSummary {
  const maxInvoices = options.maxInvoices ?? 10;
  const tolerance = options.tolerance ?? 0.01;
  const seen = new Set<string>();
  const unique: InvoiceRow[] = [];
  let duplicatesDropped = 0;
  for (const row of rows) {
    const key = row.vendor.trim().toLowerCase() + "\u0000" +
      row.invoiceNumber.trim().toLowerCase();
    if (seen.has(key)) {
      duplicatesDropped++;
    } else {
      seen.add(key);
      unique.push(row);
    }
  }
  const kept = unique.slice(0, maxInvoices);
  const truncated = unique.length - kept.length;
  const mismatches = kept.filter((r) =>
    Math.abs(r.subtotal + r.tax - r.total) > tolerance
  );
  return {
    kept,
    duplicatesDropped,
    truncated,
    mismatches,
    subtotalSum: round2(kept.reduce((s, r) => s + r.subtotal, 0)),
    taxSum: round2(kept.reduce((s, r) => s + r.tax, 0)),
    totalSum: round2(kept.reduce((s, r) => s + r.total, 0)),
    ...(truncated > 0 && options.maxInvoices === undefined
      ? {
        upgradeHint:
          "Free lite limit reached: " + truncated +
          " invoice(s) truncated (10 per run). Full InvoiceSheet toolkit " +
          "($29 one-time, batch PDFs to Excel, no cap): " +
          "https://payhip.com/b/RpDMK?utm_source=jsr&utm_campaign=jsr_invoice" +
          " — bundle with CSV Cleaner Toolkit ($39): " +
          "https://bailey3039.gumroad.com/l/pfjeif?utm_source=jsr&utm_campaign=jsr_invoice",
      }
      : {}),
  };
}

/**
 * Parse an invoice amount written in US or European format.
 * Accepts USD-style `1,234.56` and EUR-style `1.234,56` / `119,00`,
 * with an optional `$`, `EUR` or `€` prefix. Returns `null` when the
 * text is not a parseable amount. Note: the currency itself is not
 * retained, so do not sum amounts of different currencies together.
 * @example
 * ```ts
 * import { parseAmount } from "@bailey3039/invoicesheet-lite";
 * parseAmount("EUR 1.234,56"); // 1234.56
 * parseAmount("$1,234.56"); // 1234.56
 * parseAmount("119,00"); // 119
 * ```
 */
export function parseAmount(text: string): number | null {
  const s = text.trim().replace(/^(?:\$|EUR|€)\s*/i, "").replace(/[.,]+$/, "");
  if (!/^\d[\d.,]*$/.test(s)) return null;
  let normalized: string;
  if (s.includes(",") && s.includes(".")) {
    normalized = s.lastIndexOf(",") > s.lastIndexOf(".")
      ? s.replaceAll(".", "").replace(",", ".")
      : s.replaceAll(",", "");
  } else if (s.includes(",")) {
    const tail = s.slice(s.lastIndexOf(",") + 1);
    normalized = tail.length === 2
      ? s.slice(0, s.lastIndexOf(",")).replaceAll(".", "") + "." + tail
      : s.replaceAll(",", "");
  } else {
    normalized = s;
  }
  const value = Number(normalized);
  return Number.isFinite(value) ? value : null;
}
