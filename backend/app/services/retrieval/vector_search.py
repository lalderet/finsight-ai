"""Company-scoped vector similarity search over DocumentChunk using pgvector."""
import uuid
from dataclasses import dataclass

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models.chunk import DocumentChunk
from app.models.document import Document
from app.services.embeddings.factory import get_embedding_provider


@dataclass
class RetrievedChunk:
    chunk: DocumentChunk
    document_title: str
    similarity: float


def retrieve_chunks(db: Session, company_id: uuid.UUID, query: str, top_k: int = 8) -> list[RetrievedChunk]:
    """Embed `query` and return the top_k most similar chunks for this company.

    Uses pgvector's cosine distance operator (`<=>`). Similarity is reported
    as 1 - cosine_distance so higher is better.
    """
    provider = get_embedding_provider()
    query_embedding = provider.embed_text(query)

    distance = DocumentChunk.embedding.cosine_distance(query_embedding).label("distance")

    stmt = (
        select(DocumentChunk, Document.title, distance)
        .join(Document, Document.id == DocumentChunk.document_id)
        .where(DocumentChunk.company_id == company_id)
        .where(DocumentChunk.embedding.is_not(None))
        .order_by(distance.asc())
        .limit(top_k)
    )

    results: list[RetrievedChunk] = []
    for chunk, document_title, dist in db.execute(stmt).all():
        similarity = 1.0 - float(dist) if dist is not None else 0.0
        results.append(RetrievedChunk(chunk=chunk, document_title=document_title, similarity=similarity))
    return results
