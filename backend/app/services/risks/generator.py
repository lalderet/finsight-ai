"""Structured risk signal generation.

Retrieves a broad sample of a company's chunks, asks the LLM to produce
structured JSON risk signals across a fixed taxonomy, and persists them.
Falls back to clearly-labeled mock risks when no LLM key is configured.
"""
import json
import uuid

from sqlalchemy.orm import Session

from app.core.config import get_settings
from app.models.risk import RiskSignal
from app.services.rag.llm_factory import get_llm_provider
from app.services.retrieval.vector_search import retrieve_chunks

RISK_CATEGORIES = [
    "Revenue risk",
    "Margin risk",
    "Debt or liquidity risk",
    "Competitive risk",
    "Customer concentration risk",
    "Regulatory or legal risk",
    "Management uncertainty",
    "Demand weakness",
    "Cash flow risk",
]

SYSTEM_PROMPT = f"""You are an equity research risk analyst. Given excerpts from a \
company's filings, identify concrete, evidence-backed risk signals.

Only draw on the provided excerpts. Categories to consider (use only ones \
supported by evidence): {", ".join(RISK_CATEGORIES)}.

Respond with ONLY a JSON array, no prose, no markdown fences. Each item:
{{
  "risk_name": string,
  "category": one of the categories above,
  "severity": "Low" | "Medium" | "High",
  "confidence_score": number between 0 and 1,
  "explanation": string,
  "evidence_snippet_indices": [array of the [n] source indices used]
}}
"""

RISK_QUERY = (
    "revenue growth, margins, debt, liquidity, competition, customer concentration, "
    "regulatory or legal matters, management changes, demand trends, cash flow"
)


def generate_risks(db: Session, company_id: uuid.UUID, top_k: int | None = None) -> tuple[list[RiskSignal], bool]:
    settings = get_settings()
    k = top_k or settings.retrieval_top_k

    retrieved = retrieve_chunks(db, company_id=company_id, query=RISK_QUERY, top_k=k)
    llm = get_llm_provider()
    is_mock = llm.name == "mock"

    if not retrieved:
        signals = _empty_risk_placeholder(company_id)
    elif is_mock:
        signals = _mock_risks(company_id, retrieved)
    else:
        signals = _llm_risks(db, company_id, retrieved, llm)

    db.add_all(signals)
    db.commit()
    for s in signals:
        db.refresh(s)
    return signals, is_mock


def _llm_risks(db: Session, company_id: uuid.UUID, retrieved, llm) -> list[RiskSignal]:
    context_blocks = []
    for i, rc in enumerate(retrieved, start=1):
        context_blocks.append(f"[{i}] {rc.document_title} (chunk {rc.chunk.chunk_index}): {rc.chunk.chunk_text}")
    user_prompt = "Source excerpts:\n\n" + "\n\n".join(context_blocks)

    raw = llm.complete(SYSTEM_PROMPT, user_prompt, max_tokens=2000)

    try:
        parsed = json.loads(_strip_code_fence(raw))
    except (json.JSONDecodeError, TypeError):
        return _mock_risks(company_id, retrieved, note="LLM output could not be parsed as JSON; showing fallback risks.")

    signals: list[RiskSignal] = []
    for item in parsed if isinstance(parsed, list) else []:
        indices = item.get("evidence_snippet_indices") or []
        evidence_ids = [
            retrieved[i - 1].chunk.id for i in indices if isinstance(i, int) and 1 <= i <= len(retrieved)
        ]
        signals.append(
            RiskSignal(
                id=uuid.uuid4(),
                company_id=company_id,
                risk_name=str(item.get("risk_name", "Unnamed risk"))[:255],
                category=str(item.get("category", "Uncategorized"))[:64],
                severity=str(item.get("severity", "Medium"))[:16],
                confidence_score=float(item.get("confidence_score", 0.5)),
                explanation=str(item.get("explanation", "")),
                evidence_chunk_ids=evidence_ids or [rc.chunk.id for rc in retrieved[:3]],
            )
        )
    return signals or _mock_risks(company_id, retrieved, note="LLM returned no risks; showing fallback risks.")


def _strip_code_fence(text: str) -> str:
    text = text.strip()
    if text.startswith("```"):
        lines = text.splitlines()
        lines = lines[1:] if lines else lines
        if lines and lines[-1].strip().startswith("```"):
            lines = lines[:-1]
        return "\n".join(lines)
    return text


def _mock_risks(company_id: uuid.UUID, retrieved, note: str | None = None) -> list[RiskSignal]:
    prefix = "[MOCK/DEMO] "
    evidence_ids = [rc.chunk.id for rc in retrieved[:3]]
    samples = [
        ("Customer concentration in top accounts", "Customer concentration risk", "Medium", 0.55,
         "Demo output: no LLM configured. In a real run, this would explain concentration risk "
         "found in the retrieved filing excerpts."),
        ("Margin pressure from rising input costs", "Margin risk", "Medium", 0.5,
         "Demo output: no LLM configured. In a real run, this would cite specific gross/operating "
         "margin commentary from the documents."),
        ("Elevated leverage relative to peers", "Debt or liquidity risk", "Low", 0.4,
         "Demo output: no LLM configured. In a real run, this would reference balance sheet or "
         "debt covenant language from the filings."),
    ]
    extra = f" {note}" if note else ""
    return [
        RiskSignal(
            id=uuid.uuid4(),
            company_id=company_id,
            risk_name=prefix + name,
            category=category,
            severity=severity,
            confidence_score=confidence,
            explanation=explanation + extra,
            evidence_chunk_ids=evidence_ids,
        )
        for name, category, severity, confidence, explanation in samples
    ]


def _empty_risk_placeholder(company_id: uuid.UUID) -> list[RiskSignal]:
    return [
        RiskSignal(
            id=uuid.uuid4(),
            company_id=company_id,
            risk_name="[MOCK/DEMO] No documents uploaded yet",
            category="Management uncertainty",
            severity="Low",
            confidence_score=0.0,
            explanation=(
                "No processed document chunks were found for this company. Upload and process "
                "at least one document to generate evidence-backed risk signals."
            ),
            evidence_chunk_ids=[],
        )
    ]
