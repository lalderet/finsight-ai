"""Simple, thoughtful chunking with overlap and metadata.

Chunk size is measured in characters as a cheap proxy for tokens
(~4 chars/token), avoiding a tokenizer dependency for the MVP. Target
800-1200 tokens -> ~3200-4800 characters, with overlap to preserve context
across chunk boundaries.
"""
from dataclasses import dataclass, field

from app.services.ingestion.extract import ExtractedPage

CHARS_PER_TOKEN = 4


@dataclass
class Chunk:
    text: str
    chunk_index: int
    page_number: int | None = None
    section_title: str | None = None
    token_count: int = 0
    metadata: dict = field(default_factory=dict)


def chunk_pages(
    pages: list[ExtractedPage],
    document_title: str,
    document_type: str,
    target_tokens: int = 1000,
    overlap_tokens: int = 150,
) -> list[Chunk]:
    """Chunk extracted pages into overlapping windows, tracking page numbers."""
    target_chars = target_tokens * CHARS_PER_TOKEN
    overlap_chars = overlap_tokens * CHARS_PER_TOKEN

    # Concatenate pages while tracking the character offset -> page number,
    # so each chunk can report which page(s) it spans.
    full_text = ""
    offsets: list[tuple[int, int | None]] = []  # (start_offset, page_number)
    for page in pages:
        offsets.append((len(full_text), page.page_number))
        full_text += page.text + "\n\n"

    chunks: list[Chunk] = []
    start = 0
    index = 0
    text_len = len(full_text)

    if text_len == 0:
        return chunks

    while start < text_len:
        end = min(start + target_chars, text_len)

        # Prefer to break on a paragraph/sentence boundary near `end`.
        if end < text_len:
            boundary = full_text.rfind("\n\n", start, end)
            if boundary == -1 or boundary <= start:
                boundary = full_text.rfind(". ", start, end)
            if boundary != -1 and boundary > start:
                end = boundary + 1

        raw = full_text[start:end].strip()
        if raw:
            page_number = _page_for_offset(offsets, start)
            chunks.append(
                Chunk(
                    text=raw,
                    chunk_index=index,
                    page_number=page_number,
                    token_count=max(1, len(raw) // CHARS_PER_TOKEN),
                    metadata={
                        "document_title": document_title,
                        "document_type": document_type,
                        "char_start": start,
                        "char_end": end,
                    },
                )
            )
            index += 1

        if end >= text_len:
            break
        start = max(end - overlap_chars, start + 1)

    return chunks


def _page_for_offset(offsets: list[tuple[int, int | None]], char_offset: int) -> int | None:
    page = None
    for start_offset, page_number in offsets:
        if start_offset <= char_offset:
            page = page_number
        else:
            break
    return page
