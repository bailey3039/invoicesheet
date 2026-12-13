#!/usr/bin/env python3
"""InvoiceSheet Lite: dedupe invoice lines and total the amount column.

Free lite edition: processes at most 50 data rows (header excluded),
fully locally, no uploads. Full InvoiceSheet (supplier invoice PDFs to
one clean Excel workbook, unlimited): https://payhip.com/b/RpDMK
Bundle with CSV Cleaner Toolkit: https://payhip.com/b/pfjeif
"""
import argparse
import json
import re
import sys

VERSION = "1.0.0"
FREE_ROW_LIMIT = 50
FULL_URL = "https://payhip.com/b/RpDMK?utm_source=winget&utm_medium=cli&utm_campaign=winget_invoice"
BUNDLE_URL = "https://payhip.com/b/pfjeif?utm_source=winget&utm_medium=cli&utm_campaign=winget_invoice"


def parse_amount(s):
    if s is None:
        return None
    cleaned = re.sub(r"[$€£,\s]", "", str(s))
    if re.fullmatch(r"-?\d+(\.\d+)?", cleaned):
        return float(cleaned)
    return None


def amount_column(rows):
    width = max((len(r.split(",")) for r in rows), default=0)
    for c in range(width - 1, -1, -1):
        ok = n = 0
        for r in rows:
            if not r.strip():
                continue
            n += 1
            parts = r.split(",")
            if c < len(parts) and parse_amount(parts[c]) is not None:
                ok += 1
        if n and ok / n >= 0.5:
            return c
    return -1


def check_invoice(text):
    lines = text.replace("\r\n", "\n").replace("\r", "\n").split("\n")
    had_nl = len(lines) > 1 and lines[-1] == ""
    if had_nl:
        lines.pop()
    if not lines:
        return {"text": "", "removed": 0, "total": 0, "truncated": False,
                "processed_rows": 0, "amount_column": -1}
    header = ",".join(c.strip() for c in lines[0].split(","))
    data = lines[1:]
    head, tail = data[:FREE_ROW_LIMIT], data[FREE_ROW_LIMIT:]
    col = amount_column([r for r in head if r.strip()])
    seen, kept, removed, total = set(), [], 0, 0.0
    for row in head:
        row = ",".join(c.strip() for c in row.split(","))
        if not row.strip() or row in seen:
            removed += 1
            continue
        seen.add(row)
        kept.append(row)
        if col >= 0:
            parts = row.split(",")
            if col < len(parts):
                a = parse_amount(parts[col])
                if a is not None:
                    total += a
    total = round(total * 100) / 100
    out = "\n".join([header] + kept + tail) + ("\n" if had_nl else "")
    return {"text": out, "removed": removed, "total": total,
            "truncated": len(tail) > 0, "processed_rows": len(head),
            "amount_column": col}


def main(argv=None):
    p = argparse.ArgumentParser(
        prog="invoicesheet",
        description="InvoiceSheet Lite: dedupe invoice lines and total the "
                    "amount column locally (free, up to 50 data rows).")
    p.add_argument("input", nargs="?", help="input invoice-lines CSV file")
    p.add_argument("-o", "--output", help="write cleaned CSV here (default: stdout)")
    p.add_argument("--report", help="write a JSON report here")
    p.add_argument("--version", action="version",
                   version=f"InvoiceSheet Lite {VERSION}")
    args = p.parse_args(argv)
    if not args.input:
        p.print_help()
        print(f"\nFull InvoiceSheet ($29 one-time): {FULL_URL}")
        print(f"Bundle with CSV Cleaner Toolkit ($39): {BUNDLE_URL}")
        return 0
    with open(args.input, encoding="utf-8-sig") as f:
        text = f.read()
    data_rows = max(0, len([l for l in text.replace("\r\n", "\n").split("\n")]) - 1)
    # trailing newline creates an empty last element; do not count it
    if text.endswith("\n"):
        data_rows -= 1
    if data_rows > FREE_ROW_LIMIT:
        print(f"InvoiceSheet Lite is free for up to {FREE_ROW_LIMIT} data rows; "
              f"this file has {data_rows}.", file=sys.stderr)
        print(f"Full InvoiceSheet ($29 one-time, unlimited): {FULL_URL}",
              file=sys.stderr)
        print(f"Bundle with CSV Cleaner Toolkit ($39): {BUNDLE_URL}",
              file=sys.stderr)
        return 2
    result = check_invoice(text)
    if args.output:
        with open(args.output, "w", encoding="utf-8", newline="") as f:
            f.write(result["text"])
    else:
        sys.stdout.write(result["text"])
    report = {k: result[k] for k in
              ("removed", "total", "truncated", "processed_rows", "amount_column")}
    report["free_row_limit"] = FREE_ROW_LIMIT
    report["full_version_url"] = FULL_URL
    if args.report:
        with open(args.report, "w", encoding="utf-8") as f:
            json.dump(report, f, indent=2)
    print(f"removed={result['removed']} total={result['total']:.2f} "
          f"rows={result['processed_rows']}", file=sys.stderr)
    return 0


if __name__ == "__main__":
    sys.exit(main())
