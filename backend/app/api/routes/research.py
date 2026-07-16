from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.api.deps import get_company_or_404
from app.db.session import get_db
from app.schemas.research import (
    AskRequest,
    AskResponse,
    RetrieveRequest,
    RetrieveResponse,
    SourceSnippet,
)
from app.services.rag.qa import answer_question
from app.services.retrieval.vector_search import retrieve_chunks

router = APIRouter(tags=["research"])


def _to_snippet(rc) -> SourceSnippet:
    text = rc.chunk.chunk_text
    snippet = text[:500] + ("..." if len(text) > 500 else "")
    return SourceSnippet(
        chunk_id=rc.chunk.id,
        document_id=rc.chunk.document_id,
        document_title=rc.document_title,
        chunk_index=rc.chunk.chunk_index,
        section_title=rc.chunk.section_title,
        page_number=rc.chunk.page_number,
        snippet=snippet,
        similarity=round(rc.similarity, 4),
    )


@router.post("/api/companies/{ticker}/research/retrieve", response_model=RetrieveResponse)
def retrieve(ticker: str, payload: RetrieveRequest, db: Session = Depends(get_db)) -> RetrieveResponse:
    company = get_company_or_404(ticker, db)
    results = retrieve_chunks(db, company_id=company.id, query=payload.query, top_k=payload.top_k or 8)
    return RetrieveResponse(query=payload.query, results=[_to_snippet(rc) for rc in results])


@router.post("/api/companies/{ticker}/research/ask", response_model=AskResponse)
def ask(ticker: str, payload: AskRequest, db: Session = Depends(get_db)) -> AskResponse:
    company = get_company_or_404(ticker, db)
    result = answer_question(db, company_id=company.id, question_text=payload.question, top_k=payload.top_k)

    return AskResponse(
        question_id=result["question"].id,
        answer_id=result["answer"].id,
        question=payload.question,
        answer=result["answer"].answer_text,
        citations=[_to_snippet(rc) for rc in result["retrieved"]],
        confidence_score=float(result["answer"].confidence_score) if result["answer"].confidence_score is not None else None,
        is_mock=result["is_mock"],
        created_at=result["answer"].created_at,
    )
