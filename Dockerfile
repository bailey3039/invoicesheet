FROM python:3.12-slim

LABEL org.opencontainers.image.source="https://github.com/bailey3039/invoicesheet"
LABEL org.opencontainers.image.description="InvoiceSheet Lite: convert up to 10 invoice PDFs per run to an Excel workbook, locally. Full version $29: https://payhip.com/b/RpDMK?utm_source=ghcr&utm_campaign=docker_invoice"
LABEL org.opencontainers.image.licenses="MIT"

WORKDIR /app
COPY pypi/ ./pypi/
COPY DOCKER.md /usr/share/doc/invoicesheet-lite/DOCKER.md
RUN pip install --no-cache-dir ./pypi && invoicesheet-lite --version

WORKDIR /work
ENTRYPOINT ["invoicesheet-lite"]
CMD ["--help"]
