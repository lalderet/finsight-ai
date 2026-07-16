"""Investment memo generation using retrieved chunks + existing risk signals."""
import uuid

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.core.config import get_settings
from app.models.company import Company
from app.models.memo import InvestmentMemo
from app.models.risk import RiskSignal
from app.services.rag.llm_factory import get_llm_provider
from app.services.retrieval.vector_search import retrieve_chunks

MEMO_SECTIONS = [
    "Executive Summary",
    "Company Overview",
    "Business Model",
    "Investment Thesis",
    "Key Financial Trends",
    "Management Commentary",
    "Risk Signals",
    "Catalysts",
    "Valuation Discussion",
    "Open Questions",
    "Source References",
]

SYSTEM_PROMPT = f"""You are a buy-side equity research associate drafting an internal \
investment memo. Use ONLY the provided source excerpts and risk signals -- do not \
invent financial figures or facts not present in the context.

Structure the memo with these exact section headings, in order:
{chr(10).join(f"{i+1}. {s}" for i, s in enumerate(MEMO_SECTIONS))}

Under "Source References", list the [n] indices actually cited in the memo. Under \
"Open Questions", note where the evidence was insufficient. Keep the tone analytical, \
specific, and non-promotional.
"""


def generate_memo(db: Session, company_id: uuid.UUID, top_k: int | None = None) -> tuple[InvestmentMemo, bool]:
    settings = get_settings()
    k = top_k or settings.retrieval_top_k

    company = db.execute(select(Company).where(Company.id == company_id)).scalar_one()
    retrieved = retrieve_chunks(db, company_id=company_id, query=f"{company.name} overview business financials risks", top_k=k)
    existing_risks = db.execute(
        select(RiskSignal).where(RiskSignal.company_id == company_id).order_by(RiskSignal.created_at.desc()).limit(10)
    ).scalars().all()

    llm = get_llm_provider()
    is_mock = llm.name == "mock" or not retrieved

    if is_mock:
        memo_text = _mock_memo(company, retrieved, existing_risks)
    else:
        memo_text = _llm_memo(company, retrieved, existing_risks, llm)

    memo = InvestmentMemo(
        id=uuid.uuid4(),
        company_id=company_id,
        memo_title=f"{company.name} ({company.ticker}) — Investment Memo",
        memo_text=memo_text,
        cited_chunk_ids=[rc.chunk.id for rc in retrieved],
    )
    db.add(memo)
    db.commit()
    db.refresh(memo)
    return memo, is_mock


def _context_and_risks(retrieved, risks) -> str:
    context_blocks = [
        f"[{i}] {rc.document_title} (chunk {rc.chunk.chunk_index}): {rc.chunk.chunk_text}"
        for i, rc in enumerate(retrieved, start=1)
    ]
    risk_blocks = [f"- {r.risk_name} ({r.category}, severity={r.severity}): {r.explanation}" for r in risks]
    parts = ["Source excerpts:\n\n" + "\n\n".join(context_blocks)]
    if risk_blocks:
        parts.append("Existing risk signals:\n" + "\n".join(risk_blocks))
    return "\n\n".join(parts)


def _llm_memo(company: Company, retrieved, risks, llm) -> str:
    user_prompt = (
        f"Company: {company.name} ({company.ticker})\n\n" + _context_and_risks(retrieved, risks)
    )
    return llm.complete(SYSTEM_PROMPT, user_prompt, max_tokens=3000)


def _mock_memo(company: Company, retrieved, risks) -> str:
    lines = [
        "[MOCK/DEMO MEMO — no LLM API key configured or no processed documents yet]",
        "",
        f"# {company.name} ({company.ticker}) — Investment Memo (DEMO)",
        "",
    ]
    risk_summary = (
        "\n".join(f"- {r.risk_name} ({r.severity})" for r in risks)
        if risks
        else "- No risk signals generated yet. Run the risk generator first."
    )
    source_refs = (
        "\n".join(f"[{i}] {rc.document_title} (chunk {rc.chunk.chunk_index})" for i, rc in enumerate(retrieved, start=1))
        if retrieved
        else "- No source documents processed yet. Upload and process documents to enable citations."
    )

    for section in MEMO_SECTIONS:
        lines.append(f"## {section}")
        if section == "Risk Signals":
            lines.append(risk_summary)
        elif section == "Source References":
            lines.append(source_refs)
        else:
            lines.append(
                f"This is placeholder demo text for the '{section}' section. Once an LLM_PROVIDER "
                "with a valid API key is configured, this section will be generated from the "
                "company's actual document excerpts, citing sources like [1], [2]."
            )
        lines.append("")

    return "\n".join(lines)
