# InvoiceSheet Lite — Docker image

Convert a folder of supplier invoice / receipt PDFs into one clean Excel
workbook — locally, without uploading financial documents anywhere.

## Pull and run

```bash
docker pull ghcr.io/bailey3039/invoicesheet-lite:latest
docker run --rm -v "$PWD/invoices:/work/invoices" -v "$PWD:/work/out" \
  ghcr.io/bailey3039/invoicesheet-lite:latest /work/invoices -o /work/out/invoices.xlsx
```

The workbook has an **Invoices** sheet (file, vendor, invoice number, date,
subtotal, tax, total, line-item count) and a **Review** sheet flagging
missing totals, subtotal + tax mismatches, unparsed line items, unknown
vendors, and duplicate vendor + invoice-number pairs.

## Free lite tier

- **Free limit: up to 10 PDF files per run**, basic fields only.
- Local processing only — no accounts, no uploads.

## Full version

Need unlimited batches, the browser version, templates and sample packs?

- **InvoiceSheet full version — $29 one-time:**
  https://payhip.com/b/RpDMK?utm_source=ghcr&utm_campaign=docker_invoice
- **$39 bundle (InvoiceSheet $29 + CSV Cleaner Toolkit $19 = $48, save $9):**
  https://bailey3039.gumroad.com/l/pfjeif?utm_source=ghcr&utm_campaign=docker_invoice

## License

MIT (lite CLI). The full InvoiceSheet toolkit is a separate commercial product.
