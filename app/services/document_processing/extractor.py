
from pathlib import Path

from docx import Document
from pypdf import PdfReader


SUPPORTED_EXTENSIONS = {".pdf", ".docx", ".txt"}


def extract_text(file_path: str | Path) -> str:
    """
    Extract text from supported document formats.

    Supports PDF, DOCX, and TXT files.
    Returns cleaned text.
    """
    path = Path(file_path)

    if not path.exists():
        raise FileNotFoundError(f"Document not found: {path}")

    extension = path.suffix.lower()

    if extension not in SUPPORTED_EXTENSIONS:
        raise ValueError(
            f"Unsupported file format: {extension}"
        )

    if extension == ".pdf":
        text = _extract_pdf(path)

    elif extension == ".docx":
        text = _extract_docx(path)

    else:
        text = _extract_txt(path)

    cleaned_text = _clean_text(text)

    if not cleaned_text:
        raise ValueError(
            "No readable text found in the document."
        )

    return cleaned_text


def _extract_pdf(path: Path) -> str:
    reader = PdfReader(str(path))

    pages = []

    for page in reader.pages:
        page_text = page.extract_text() or ""
        pages.append(page_text)

    return "\n".join(pages)


def _extract_docx(path: Path) -> str:
    document = Document(str(path))

    paragraphs = [
        paragraph.text
        for paragraph in document.paragraphs
        if paragraph.text.strip()
    ]

    return "\n".join(paragraphs)


def _extract_txt(path: Path) -> str:
    return path.read_text(encoding="utf-8-sig")


def _clean_text(text: str) -> str:
    lines = [
        " ".join(line.split())
        for line in text.splitlines()
        if line.strip()
    ]

    return "\n".join(lines)
