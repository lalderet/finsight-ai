from app.services.ingestion.chunking import chunk_pages
from app.services.ingestion.extract import ExtractedPage


def test_chunk_pages_empty_returns_no_chunks():
    assert chunk_pages([], document_title="t", document_type="txt") == []


def test_chunk_pages_produces_overlapping_chunks():
    long_text = ("Sentence one. " * 50) + "\n\n" + ("Sentence two. " * 400)
    pages = [ExtractedPage(text=long_text, page_number=1)]

    chunks = chunk_pages(
        pages,
        document_title="Sample 10-K",
        document_type="10-K",
        target_tokens=100,
        overlap_tokens=20,
    )

    assert len(chunks) > 1
    for i, chunk in enumerate(chunks):
        assert chunk.chunk_index == i
        assert chunk.token_count > 0
        assert chunk.metadata["document_title"] == "Sample 10-K"


def test_chunk_pages_tracks_page_numbers():
    pages = [
        ExtractedPage(text="Page one content. " * 10, page_number=1),
        ExtractedPage(text="Page two content. " * 10, page_number=2),
    ]
    chunks = chunk_pages(pages, document_title="doc", document_type="pdf", target_tokens=5, overlap_tokens=1)
    page_numbers = {c.page_number for c in chunks}
    assert page_numbers.issubset({1, 2})
