#!/usr/bin/env python3
"""Smoke test helpers for the invoicesheet-lite GHCR image (stdlib only).

gen <dir>    write 12 sample invoice PDFs (free limit is 10 per run)
verify <xlsx> assert 10 invoices processed, vendor/total parsed
"""
import sys, zipfile
from pathlib import Path

def pdf_bytes(lines):
    content = "BT /F1 12 Tf 50 800 Td " + " ".join(
        f"({line}) Tj 0 -20 Td" for line in lines) + " ET"
    objs = [
        "<< /Type /Catalog /Pages 2 0 R >>",
        "<< /Type /Pages /Kids [3 0 R] /Count 1 >>",
        "<< /Type /Page /Parent 2 0 R /MediaBox [0 0 612 842] "
        "/Contents 4 0 R /Resources << /Font << /F1 5 0 R >> >> >>",
        f"<< /Length {len(content)} >>\nstream\n{content}\nendstream",
        "<< /Type /Font /Subtype /Type1 /BaseFont /Helvetica >>",
    ]
    out = "%PDF-1.4\n"
    offsets = []
    for i, body in enumerate(objs, 1):
        offsets.append(len(out.encode()))
        out += f"{i} 0 obj\n{body}\nendobj\n"
    xref = len(out.encode())
    out += f"xref\n0 {len(objs)+1}\n0000000000 65535 f \n"
    for off in offsets:
        out += f"{off:010d} 00000 n \n"
    out += (f"trailer\n<< /Size {len(objs)+1} /Root 1 0 R >>\n"
            f"startxref\n{xref}\n%%EOF\n")
    return out.encode()

def gen(folder):
    folder = Path(folder); folder.mkdir(parents=True, exist_ok=True)
    for n in range(1, 13):
        lines = ["Vendor: Acme Ltd", f"Invoice No: INV-{n:03d}", "2026-12-01",
                 "Widget 2 12.50 25.00", "Subtotal: $25.00",
                 "Tax: $2.50", "Total: $27.50"]
        (folder / f"invoice-{n:02d}.pdf").write_bytes(pdf_bytes(lines))
    print("generated 12 sample PDFs in", folder)

def verify(xlsx):
    with zipfile.ZipFile(xlsx) as z:
        sheet = z.read("xl/worksheets/sheet1.xml").decode()
        # openpyxl writes inline strings by default: search all XML parts
        shared = "".join(z.read(n).decode("utf-8", "ignore")
                         for n in z.namelist() if n.endswith(".xml"))
    rows = sheet.count("<row ")
    assert rows == 11, f"expected header + 10 invoices (free limit), got {rows} rows"
    assert "Acme Ltd" in shared, "vendor not parsed"
    assert "27.5" in sheet, "total 27.50 not parsed"
    print(f"SMOKE_OK rows={rows} vendor=Acme Ltd total=27.5")

if __name__ == "__main__":
    cmd, arg = sys.argv[1], sys.argv[2]
    gen(arg) if cmd == "gen" else verify(arg)
