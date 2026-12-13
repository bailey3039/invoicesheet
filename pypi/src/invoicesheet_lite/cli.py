#!/usr/bin/env python3
"""InvoiceSheet Lite — convert up to 10 invoice/receipt PDFs into an Excel workbook.
Local only: no file is uploaded anywhere. Free lite tier of InvoiceSheet.
Full version ($29): https://payhip.com/b/RpDMK?utm_source=pypi&utm_campaign=pypi_invoice
Usage: invoicesheet-lite <pdf_folder> [-o output.xlsx]
"""

FREE_LIMIT = 10
__version__ = "0.1.2"
import argparse, re, sys
from pathlib import Path

DATE_RE = re.compile(r"(\d{4}-\d{2}-\d{2}|\d{2}/\d{2}/\d{4}|\d{2} [A-Z][a-z]{2} \d{4})")
INV_RE = re.compile(r"(?:Invoice\s*No|Invoice #)[\s:]*([A-Z0-9\-]{3,})", re.I)
INV_SHORT_RE = re.compile(r"\b(INV-[A-Z0-9\-]{3,})", re.I)
AMT = r"(?:\$|EUR|€)?\s*(\d[\d.,]*\d|\d)"
TOTAL_RE = re.compile(r"(?<!Sub)(?:Grand\s+)?Total[\s:]*" + AMT, re.I)
TAX_RE = re.compile(r"Tax(?:\s*\(\d+%\))?[\s:]*" + AMT, re.I)
SUBTOTAL_RE = re.compile(r"Subtotal[\s:]*" + AMT, re.I)

def parse_amount(s):
    """USD 1,234.56 and EUR 1.234,56 / 119,00 -> float; None if unparsable."""
    if not s:
        return None
    s = s.strip().rstrip('.,')
    try:
        if ',' in s and '.' in s:
            if s.rfind(',') > s.rfind('.'):  # EUR: dot=thousands, comma=decimal
                return float(s.replace('.', '').replace(',', '.'))
            return float(s.replace(',', ''))  # USD
        if ',' in s:
            head, _, tail = s.rpartition(',')
            if len(tail) == 2:  # EUR decimal comma
                return float(head.replace('.', '') + '.' + tail)
            return float(s.replace(',', ''))  # USD thousands, no decimals
        return float(s)
    except ValueError:
        return None
VENDOR_RE = re.compile(r"Vendor[\s:]*([^\n\r]+)", re.I)

def extract_text(path):
    from pypdf import PdfReader
    return "\n".join((p.extract_text() or "") for p in PdfReader(str(path)).pages)

def parse_invoice(path):
    text = extract_text(path)
    def grab(rx, group=1):
        m = rx.search(text)
        return m.group(group).strip() if m else None
    vendor = grab(VENDOR_RE) or "UNKNOWN"
    inv_no = grab(INV_RE) or grab(INV_SHORT_RE) or Path(path).stem
    date = grab(DATE_RE) or ""
    subtotal = grab(SUBTOTAL_RE); tax = grab(TAX_RE); total = grab(TOTAL_RE)
    # line items: lines like "Description  2  12.50  25.00"
    items = []
    for line in text.splitlines():
        m = re.match(r"^(.+?)\s+(\d+)\s+([\d,]+\.\d{2})\s+([\d,]+\.\d{2})\s*$", line.strip())
        if m and not any(k in m.group(1).lower() for k in ("description", "subtotal", "tax", "total")):
            items.append((m.group(1).strip(), int(m.group(2)), float(m.group(3).replace(",", "")), float(m.group(4).replace(",", ""))))
    def f(x):
        return parse_amount(x)
    return {"file": Path(path).name, "vendor": vendor, "invoice_no": inv_no, "date": date,
            "subtotal": f(subtotal), "tax": f(tax), "total": f(total), "items": items, "text": text}

def main():
    ap = argparse.ArgumentParser(description="InvoiceSheet Lite: batch-convert invoice PDFs to Excel (free, up to 10 PDFs/run)")
    ap.add_argument("--version", action="version", version="invoicesheet-lite " + __version__)
    ap.add_argument("folder"); ap.add_argument("-o", "--output", default="invoices.xlsx")
    args = ap.parse_args()
    pdfs = sorted(Path(args.folder).glob("*.pdf"))
    if len(pdfs) > FREE_LIMIT:
        print(f"Free lite limit: {FREE_LIMIT} PDFs per run (found {len(pdfs)}); processing the first {FREE_LIMIT}.")
        print("Full version ($29, unlimited): https://payhip.com/b/RpDMK?utm_source=pypi&utm_campaign=pypi_invoice")
        print("Bundle with CSV Cleaner Toolkit ($19): both for $39 at https://bailey3039.gumroad.com/l/pfjeif?utm_source=pypi&utm_medium=cli&utm_campaign=invoice_cli_overlimit_bundle")
        pdfs = pdfs[:FREE_LIMIT]
    if not pdfs:
        print("No PDFs found in", args.folder); sys.exit(1)
    from openpyxl import Workbook
    from openpyxl.styles import Font
    wb = Workbook()
    ws = wb.active; ws.title = "Invoices"
    ws.append(["File", "Vendor", "Invoice No", "Date", "Subtotal", "Tax", "Total", "Line Items", "Needs Review"])
    rev = wb.create_sheet("Review")
    rev.append(["File", "Invoice No", "Field", "Issue"])
    seen, dupes = set(), 0
    for p in pdfs:
        r = parse_invoice(p)
        key = (r["vendor"].lower(), r["invoice_no"].lower())
        if key in seen:
            dupes += 1
            rev.append([r["file"], r["invoice_no"], "duplicate", "Same vendor + invoice number seen twice; skipped from totals."])
            continue
        seen.add(key)
        issues = []
        if r["total"] is None: issues.append(("total", "Total amount not detected"))
        if r["subtotal"] is not None and r["tax"] is not None and r["total"] is not None:
            if abs(r["subtotal"] + r["tax"] - r["total"]) > 0.01:
                issues.append(("total", f"Subtotal ({r['subtotal']}) + Tax ({r['tax']}) != Total ({r['total']})"))
        if not r["items"]: issues.append(("line_items", "No line items parsed"))
        if r["vendor"] == "UNKNOWN": issues.append(("vendor", "Vendor not detected"))
        ws.append([r["file"], r["vendor"], r["invoice_no"], r["date"], r["subtotal"], r["tax"], r["total"], len(r["items"]), "; ".join(i[1] for i in issues)])
        for field, issue in issues:
            rev.append([r["file"], r["invoice_no"], field, issue])
    for ws_ in (ws, rev):
        for cell in ws_[1]: cell.font = Font(bold=True)
        for col in ws_.columns:
            ws_.column_dimensions[col[0].column_letter].width = 22
    wb.save(args.output)
    print(f"Processed {len(pdfs)} PDFs ({dupes} duplicates skipped) -> {args.output}")
    print(f"Review sheet: {rev.max_row - 1} flagged issue(s).")

if __name__ == "__main__":
    main()
