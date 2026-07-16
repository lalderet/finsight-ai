import uuid
from pathlib import Path

from fastapi import APIRouter, Depends, File, Form, HTTPException, UploadFile
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.api.deps import get_company_or_404
from app.core.config import get_settings
from app.db.session import get_db
from app.models.document import Document
from app.schemas.document import (
    DocumentProcessResponse,
    DocumentRead,
    DocumentUploadResponse,
)
from app.services.ingestion.pipeline import process_document

router = APIRouter(tags=["documents"])

ALLOWED_EXTENSIONS = {".pdf", ".txt", ".md", ".markdown"}


@router.post("/api/companies/{ticker}/documents/upload", response_model=DocumentUploadResponse, status_code=201)
async def upload_document(
    ticker: str,
    file: UploadFile = File(...),
    title: str | None = Form(None),
    document_type: str = Form("other"),
    db: Session = Depends(get_db),
) -> DocumentUploadResponse:
    company = get_company_or_404(ticker, db)
    settings = get_settings()

    suffix = Path(file.filename or "").suffix.lower()
    if suffix not in ALLOWED_EXTENSIONS:
        raise HTTPException(status_code=400, detail=f"Unsupported file type '{suffix}'. Allowed: {sorted(ALLOWED_EXTENSIONS)}")

    upload_dir = Path(settings.upload_dir) / str(company.id)
    upload_dir.mkdir(parents=True, exist_ok=True)

    doc_id = uuid.uuid4()
    dest_path = upload_dir / f"{doc_id}{suffix}"
    contents = await file.read()
    dest_path.write_bytes(contents)

    document = Document(
        id=doc_id,
        company_id=company.id,
        title=title or file.filename or "Untitled document",
        document_type=document_type,
        file_path=str(dest_path),
        status="pending",
    )
    db.add(document)
    db.commit()
    db.refresh(document)

    return DocumentUploadResponse(
        document=DocumentRead.model_validate(document),
        message="Document uploaded. Call the /process endpoint to extract, chunk, and embed it.",
    )


@router.get("/api/companies/{ticker}/documents", response_model=list[DocumentRead])
def list_documents(ticker: str, db: Session = Depends(get_db)) -> list[Document]:
    company = get_company_or_404(ticker, db)
    return db.execute(
        select(Document).where(Document.company_id == company.id).order_by(Document.created_at.desc())
    ).scalars().all()


@router.post("/api/documents/{document_id}/process", response_model=DocumentProcessResponse)
def process_document_endpoint(document_id: uuid.UUID, db: Session = Depends(get_db)) -> DocumentProcessResponse:
    document = db.get(Document, document_id)
    if document is None:
        raise HTTPException(status_code=404, detail="Document not found")

    try:
        chunk_count = process_document(db, document)
    except Exception as exc:
        raise HTTPException(status_code=500, detail=f"Processing failed: {exc}") from exc

    return DocumentProcessResponse(
        document_id=document.id,
        status=document.status,
        chunk_count=chunk_count,
        message="Document processed successfully." if document.status == "processed" else "Document processing failed.",
    )
