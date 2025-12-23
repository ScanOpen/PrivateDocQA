import os
from dataclasses import dataclass
from typing import List, Tuple
from pypdf import PdfReader

UPLOADS_DIR = os.path.join(os.path.dirname(__file__), "..", "storage", "uploads")


@dataclass
class Document:
    doc_id: str
    filename: str
    pages: List[Tuple[str, int | None]]


def list_uploaded_files() -> List[str]:
    if not os.path.isdir(UPLOADS_DIR):
        return []
    return [os.path.join(UPLOADS_DIR, name) for name in os.listdir(UPLOADS_DIR)]


def parse_upload_filename(path: str) -> Tuple[str, str]:
    base = os.path.basename(path)
    if "__" not in base:
        return base, base
    doc_id, filename = base.split("__", 1)
    return doc_id, filename


def read_pdf(path: str) -> List[Tuple[str, int]]:
    reader = PdfReader(path)
    pages = []
    for i, page in enumerate(reader.pages, start=1):
        text = page.extract_text() or ""
        if text.strip():
            pages.append((text, i))
    return pages


def read_text_file(path: str) -> List[Tuple[str, None]]:
    with open(path, "r", encoding="utf-8", errors="ignore") as f:
        text = f.read()
    return [(text, None)]


def load_document(path: str) -> Document:
    doc_id, filename = parse_upload_filename(path)
    ext = os.path.splitext(filename)[1].lower()
    if ext == ".pdf":
        pages = read_pdf(path)
    else:
        pages = read_text_file(path)
    return Document(doc_id=doc_id, filename=filename, pages=pages)
