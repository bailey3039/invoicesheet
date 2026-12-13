# InvoiceSheet

Stop typing invoices into Excel by hand. Turn a whole folder of supplier invoice PDFs into one clean Excel workbook — locally, no upload. Your financial files never leave your computer.

## Where to get it

- **Full toolkit — $29 one-time (Payhip):** https://payhip.com/b/RpDMK?utm_source=github&utm_medium=readme&utm_campaign=github_invoice
- **Also on Gumroad:** https://bailey3039.gumroad.com/l/mgbptm
- **Save with the $39 bundle:** InvoiceSheet ($29) + CSV Cleaner Toolkit ($19) = $48 separately, bundle $39 (save $9): https://bailey3039.gumroad.com/l/pfjeif?utm_source=github&utm_medium=readme&utm_campaign=invoice_readme_bundle

## What you get

- Batch tool: folder of PDFs → Excel with Invoices + Review sheets, totals reconciliation, duplicate detection
- Excel template + step-by-step tutorial + 3 sample invoices
- Free browser version: single PDF → CSV, 100% in-browser

## Install the free lite CLI (PyPI)

```bash
pip install invoicesheet-lite
pipx install invoicesheet-lite
uvx invoicesheet-lite
mise use pypi:invoicesheet-lite
invoicesheet-lite ./my-invoices -o invoices.xlsx
```

Free lite tier: up to 10 PDF files per run, basic fields, 100% local.
Package page: https://pypi.org/project/invoicesheet-lite/

## Install the free lite CLI (Homebrew, macOS / Linux)

```bash
brew tap bailey3039/tap
brew install invoicesheet-lite
invoicesheet-lite ./my-invoices -o invoices.xlsx
```

Same free lite tier (up to 10 PDF files per run). Tap: https://github.com/bailey3039/homebrew-tap

## Install the free lite CLI (Scoop, Windows)

```powershell
scoop bucket add bailey3039 https://github.com/bailey3039/scoop-bucket
scoop install invoicesheet-lite
invoicesheet-lite .\my-invoices -o invoices.xlsx
```

Same free lite tier (up to 10 PDF files per run). Bucket: https://github.com/bailey3039/scoop-bucket

## Install the free lite CLI (asdf, macOS / Linux)

```bash
asdf plugin add invoicesheet https://github.com/bailey3039/asdf-invoicesheet
asdf install invoicesheet 0.1.0
asdf global invoicesheet 0.1.0
invoicesheet-lite ./my-invoices -o invoices.xlsx
```

Same free lite tier (up to 10 PDF files per run). Plugin: https://github.com/bailey3039/asdf-invoicesheet

## Container image (GHCR / Docker Hub)

```bash
docker pull ghcr.io/bailey3039/invoicesheet-lite:latest
docker pull docker.io/bailey3039/invoicesheet-lite:latest
```

Same free lite tier (up to 10 PDF files per run), 100% local.

## Editor extension (Open VSX, free lite)

InvoiceSheet Lite for VS Code-compatible editors: https://open-vsx.org/extension/bailey3039/invoicesheet-lite?utm_source=github&utm_medium=readme&utm_campaign=readme_install

Free lite tier in your editor; full toolkit $29: https://payhip.com/b/RpDMK and $39 bundle: https://bailey3039.gumroad.com/l/pfjeif

## Editor extension (VS Code Marketplace, free lite)

InvoiceSheet Lite for VS Code: https://marketplace.visualstudio.com/items?itemName=bailey3039.invoicesheet-lite&utm_source=github&utm_medium=readme&utm_campaign=readme_install

LibHunt project page: https://www.libhunt.com/r/invoicesheet?utm_source=github&utm_medium=readme&utm_campaign=readme_libhunt

GitHub Action (CI): https://github.com/marketplace/actions/invoicesheet-extract-lite?utm_source=github&utm_medium=readme&utm_campaign=readme_gh_action

Free lite tier in VS Code; full toolkit $29: https://payhip.com/b/RpDMK and $39 bundle: https://bailey3039.gumroad.com/l/pfjeif

## JSR lite package (Deno / JS)

`@bailey3039/invoicesheet-lite` dedupes invoice rows by vendor + invoice
number, checks subtotal + tax against the stated total, and sums everything
up — locally, no uploads. Free lite tier: up to 10 invoices per run.

```bash
deno add jsr:@bailey3039/invoicesheet-lite
```

```ts
import { summarizeInvoices } from "@bailey3039/invoicesheet-lite";
```

Package page: https://jsr.io/@bailey3039/invoicesheet-lite

- **Free single-file browser version:** https://intensely-oreo-211.rehost.page/
- **Full InvoiceSheet — $29 one-time:** https://payhip.com/b/RpDMK?utm_source=jsr&utm_campaign=jsr_invoice
- **$39 bundle (InvoiceSheet + CSV Cleaner Toolkit, save $9):** https://bailey3039.gumroad.com/l/pfjeif?utm_source=jsr&utm_campaign=jsr_invoice
