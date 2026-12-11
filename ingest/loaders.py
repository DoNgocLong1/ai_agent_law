"""Đọc PDF, DOCX, MD thành markdown bằng Docling."""
from pathlib import Path

SUPPORTED = {".pdf", ".docx", ".md"}


def load(path: Path) -> str:
    if path.suffix == ".md":
        return path.read_text(encoding="utf-8")

    from docling.document_converter import DocumentConverter

    return DocumentConverter().convert(path).document.export_to_markdown()
