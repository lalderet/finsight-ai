"""RAG question-answering: retrieve company-scoped chunks, ground an LLM answer in them."""
import uuid

from sqlalchemy.orm import Session

from app.core.config import get_settings
from app.models.research import GeneratedAnswer, ResearchQuestion
from app.services.rag.llm_factory import get_llm_provider
from app.services.retrieval.vector_search import RetrievedChunk, retrieve_chunks

SYSTEM_PROMPT = """You are a thoughtful junior investment research analyst assisting \
with equity research on a specific public company. You answer strictly using the \
provided source excerpts from that company's filings and documents.

Rules:
- Use ONLY the retrieved context below. Do not use outside knowledge about the company.
- Cite which source snippet(s) support each claim using their [n] label.
- If the context does not contain enough evidence to answer, say so plainly \
  instead of guessing.
- Avoid generic, boilerplate finance language. Be specific to what the \
  documents actually say.
- Be concise and analytical, not promotional.
"""


def _build_user_prompt(question: str, chunks: list[RetrievedChunk]) -> str:
    if not chunks:
        return (
            f"Question: {question}\n\n"
            "No source excerpts were retrieved for this company. There is no "
            "uploaded document evidence available."
        )

    context_blocks = []
    for i, rc in enumerate(chunks, start=1):
        page = f", page {rc.chunk.page_number}" if rc.chunk.page_number else ""
        context_blocks.append(
            f"[{i}] Source: {rc.document_title}{page} (chunk {rc.chunk.chunk_index})\n{rc.chunk.chunk_text}"
        )
    context = "\n\n".join(context_blocks)

    return (
        f"Question: {question}\n\n"
        f"Retrieved source excerpts:\n\n{context}\n\n"
        "Write a grounded answer to the question using only the excerpts above, "
        "citing snippets by their [n] label."
    )


def answer_question(db: Session, company_id: uuid.UUID, question_text: str, top_k: int | None = None) -> dict:
    settings = get_settings()
    k = top_k or settings.retrieval_top_k

    retrieved = retrieve_chunks(db, company_id=company_id, query=question_text, top_k=k)

    llm = get_llm_provider()
    user_prompt = _build_user_prompt(question_text, retrieved)
    answer_text = llm.complete(SYSTEM_PROMPT, user_prompt)

    confidence = _estimate_confidence(retrieved)

    question = ResearchQuestion(id=uuid.uuid4(), company_id=company_id, question=question_text)
    db.add(question)
    db.flush()

    answer = GeneratedAnswer(
        id=uuid.uuid4(),
        question_id=question.id,
        company_id=company_id,
        answer_text=answer_text,
        cited_chunk_ids=[rc.chunk.id for rc in retrieved],
        confidence_score=confidence,
    )
    db.add(answer)
    db.commit()
    db.refresh(answer)
    db.refresh(question)

    return {
        "question": question,
        "answer": answer,
        "retrieved": retrieved,
        "is_mock": llm.name == "mock",
    }


def _estimate_confidence(retrieved: list[RetrievedChunk]) -> float:
    if not retrieved:
        return 0.0
    avg_similarity = sum(rc.similarity for rc in retrieved) / len(retrieved)
    return round(max(0.0, min(1.0, avg_similarity)), 3)
