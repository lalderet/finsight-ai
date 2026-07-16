"""Ingestion pipeline orchestration: extract -> clean -> chunk -> embed -> store."""
import uuid

from sqlalchemy.orm import Session

from app.core.config import get_settings
from app.models.chunk import DocumentChunk
from app.models.document import Document
from app.services.embeddings.factory import get_embedding_provider
from app.services.ingestion.chunking import chunk_pages
from app.services.ingestion.extract import clean_text, extract_pages


def process_document(db: Session, document: Document) -> int:
    """Run the full ingestion pipeline for a document already saved to disk.

    Returns the number of chunks created. Raises on unrecoverable errors;
    callers are expected to mark the document as "failed" on exception.
    """
    settings = get_settings()

    document.status = "processing"
    db.add(document)
    db.commit()

    try:
        pages = extract_pages(document.file_path)
        for page in pages:
            page.text = clean_text(page.text)

        chunks = chunk_pages(
            pages,
            document_title=document.title,
            document_type=document.document_type,
            target_tokens=settings.chunk_target_tokens,
            overlap_tokens=settings.chunk_overlap_tokens,
        )

        if not chunks:
            document.status = "failed"
            document.raw_text = ""
            db.add(document)
            db.commit()
            return 0

        document.raw_text = "\n\n".join(c.text for c in chunks)[:200_000]

        provider = get_embedding_provider()
        embeddings = provider.embed_texts([c.text for c in chunks])

        # Replace any existing chunks (re-processing case).
        db.query(DocumentChunk).filter(DocumentChunk.document_id == document.id).delete()

        for chunk, embedding in zip(chunks, embeddings, strict=True):
            db.add(
                DocumentChunk(
                    id=uuid.uuid4(),
                    document_id=document.id,
                    company_id=document.company_id,
                    chunk_text=chunk.text,
                    chunk_index=chunk.chunk_index,
                    section_title=chunk.section_title,
                    page_number=chunk.page_number,
                    token_count=chunk.token_count,
                    embedding=embedding,
                    metadata_json=chunk.metadata,
                )
            )

        document.status = "processed"
        db.add(document)
        db.commit()
        return len(chunks)

    except Exception:
        document.status = "failed"
        db.add(document)
        db.commit()
        raise
