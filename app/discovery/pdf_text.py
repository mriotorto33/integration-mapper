"""Extracción de texto desde PDFs."""

from __future__ import annotations

from io import BytesIO

from pypdf import PdfReader

from app.discovery.text import clean_pdf_text


def extract_pdf_text(pdf_bytes: bytes) -> tuple[str, int]:
    reader = PdfReader(BytesIO(pdf_bytes))
    page_count = len(reader.pages)
    chunks: list[str] = []
    for page in reader.pages:
        chunks.append(page.extract_text() or "")
    merged = "\n".join(chunks)
    return clean_pdf_text(merged), page_count