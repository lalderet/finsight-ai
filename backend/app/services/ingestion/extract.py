"""Text extraction for uploaded documents (PDF, TXT, MD)."""
import re
from dataclasses import dataclass
from pathlib import Path


@dataclass
class ExtractedPage:
    text: str
    page_number: int | None = None


def extract_pages(file_path: str) -> list[ExtractedPage]:
    """Extract text from a file, returning one ExtractedPage per PDF page
    (or a single page for plain text / markdown)."""
    suffix = Path(file_path).suffix.lower()

    if suffix == ".pdf":
        return _extract_pdf(file_path)
    if suffix in (".txt", ".md", ".markdown"):
        return _extract_plain_text(file_path)

    raise ValueError(f"Unsupported file type: {suffix}")


def _extract_pdf(file_path: str) -> list[ExtractedPage]:
    try:
        import fitz  # PyMuPDF
    except ImportError as exc:
        raise RuntimeError(
            "PyMuPDF is required for PDF extraction. Install with `pip install pymupdf`."
        ) from exc

    pages: list[ExtractedPage] = []
    with fitz.open(file_path) as doc:
        for i, page in enumerate(doc):
            text = page.get_text("text")
            pages.append(ExtractedPage(text=text, page_number=i + 1))
    return pages


def _extract_plain_text(file_path: str) -> list[ExtractedPage]:
    text = Path(file_path).read_text(encoding="utf-8", errors="ignore")
    return [ExtractedPage(text=text, page_number=None)]


def clean_text(text: str) -> str:
    """Basic cleanup: normalize whitespace, drop repeated blank lines."""
    text = text.replace("\x00", "")
    text = re.sub(r"[ \t]+", " ", text)
    text = re.sub(r"\n{3,}", "\n\n", text)
    return text.strip()
