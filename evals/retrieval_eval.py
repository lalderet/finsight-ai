#!/usr/bin/env python3
"""Simple retrieval evaluation script for FinSight AI.

Loads sample questions from test_questions.json, calls the retrieval
endpoint for each, prints the retrieved chunks alongside a naive
keyword-overlap relevance score, and (unless --no-db is passed) persists
each run as an EvaluationRun row so retrieval quality is trackable over
time instead of only visible in console output.

Usage:
    python evals/retrieval_eval.py [--base-url http://localhost:8000] [--no-db]

Requires: the backend running, and at least one processed document for the
tickers referenced in test_questions.json. DB persistence requires `psycopg`
(already a backend dependency) and a reachable DATABASE_URL.
"""
import argparse
import json
import os
import sys
import uuid
from pathlib import Path
from urllib import request as urllib_request
from urllib.error import HTTPError, URLError

QUESTIONS_PATH = Path(__file__).parent / "test_questions.json"
DEFAULT_DATABASE_URL = "postgresql+psycopg://finsight:finsight@localhost:5432/finsight"


def call_retrieve(base_url: str, ticker: str, query: str, top_k: int = 5) -> dict:
    url = f"{base_url}/api/companies/{ticker}/research/retrieve"
    payload = json.dumps({"query": query, "top_k": top_k}).encode("utf-8")
    req = urllib_request.Request(
        url, data=payload, headers={"Content-Type": "application/json"}, method="POST"
    )
    with urllib_request.urlopen(req, timeout=30) as resp:
        return json.loads(resp.read().decode("utf-8"))


def keyword_overlap_score(snippet: str, keywords: list[str]) -> float:
    if not keywords:
        return 0.0
    snippet_lower = snippet.lower()
    hits = sum(1 for kw in keywords if kw.lower() in snippet_lower)
    return round(hits / len(keywords), 2)


class EvalRunWriter:
    """Persists EvaluationRun rows via a direct DB connection.

    Deliberately independent of the `backend/app` package (raw psycopg,
    not the SQLAlchemy models) so this script stays runnable as a
    standalone evaluation tool against any FinSight deployment, not just
    one where the backend source is on PYTHONPATH.
    """

    def __init__(self, database_url: str):
        import psycopg  # local import: optional dependency, only needed for DB persistence

        # SQLAlchemy-style "postgresql+psycopg://" isn't a valid libpq DSN; strip the driver suffix.
        dsn = database_url.replace("postgresql+psycopg://", "postgresql://")
        self._conn = psycopg.connect(dsn, autocommit=True)

    def get_company_id(self, ticker: str) -> str | None:
        with self._conn.cursor() as cur:
            cur.execute("SELECT id FROM companies WHERE ticker = %s", (ticker.upper(),))
            row = cur.fetchone()
            return str(row[0]) if row else None

    def write_run(
        self,
        company_id: str,
        test_name: str,
        question: str,
        retrieved_chunk_ids: list[str],
        retrieval_score: float | None,
        notes: str,
    ) -> None:
        with self._conn.cursor() as cur:
            cur.execute(
                """
                INSERT INTO evaluation_runs
                    (id, company_id, test_name, question, retrieved_chunk_ids, retrieval_score, notes)
                VALUES (%s, %s, %s, %s, %s, %s, %s)
                """,
                (
                    str(uuid.uuid4()),
                    company_id,
                    test_name,
                    question,
                    retrieved_chunk_ids,
                    retrieval_score,
                    notes,
                ),
            )

    def close(self) -> None:
        self._conn.close()


def main() -> int:
    parser = argparse.ArgumentParser(description="Run FinSight retrieval evaluation")
    parser.add_argument("--base-url", default="http://localhost:8000")
    parser.add_argument("--top-k", type=int, default=5)
    parser.add_argument(
        "--no-db", action="store_true", help="Skip persisting results to the EvaluationRun table"
    )
    parser.add_argument(
        "--database-url",
        default=os.environ.get("DATABASE_URL", DEFAULT_DATABASE_URL),
        help="Overrides DATABASE_URL env var for persisting EvaluationRun rows",
    )
    args = parser.parse_args()

    data = json.loads(QUESTIONS_PATH.read_text())
    questions = data.get("questions", [])

    if not questions:
        print("No questions found in test_questions.json")
        return 1

    writer: EvalRunWriter | None = None
    if not args.no_db:
        try:
            writer = EvalRunWriter(args.database_url)
            print(f"Persisting EvaluationRun rows to {args.database_url}\n")
        except Exception as exc:
            print(f"DB persistence disabled (could not connect: {exc}). Continuing with console-only output.\n")

    print(f"Running {len(questions)} retrieval evaluations against {args.base_url}\n")

    for i, q in enumerate(questions, start=1):
        ticker = q["ticker"]
        question = q["question"]
        expected_keywords = q.get("expected_keywords", [])
        test_name = f"retrieval_eval_{i}"

        print(f"[{i}] {ticker} :: {question}")
        try:
            result = call_retrieve(args.base_url, ticker, question, args.top_k)
        except (HTTPError, URLError) as exc:
            print(f"    ERROR calling retrieval endpoint: {exc}\n")
            continue

        results = result.get("results", [])
        if not results:
            print("    No chunks retrieved. (Has a document been uploaded and processed for this ticker?)\n")
            if writer:
                company_id = writer.get_company_id(ticker)
                if company_id:
                    writer.write_run(
                        company_id, test_name, question, [], 0.0,
                        notes="No chunks retrieved.",
                    )
            continue

        scores = []
        chunk_ids = []
        for rank, r in enumerate(results, start=1):
            score = keyword_overlap_score(r["snippet"], expected_keywords)
            scores.append(score)
            chunk_ids.append(r["chunk_id"])
            print(
                f"    #{rank} sim={r['similarity']:.3f} kw_overlap={score:.2f} "
                f"doc='{r['document_title']}' chunk={r['chunk_index']}"
            )
            print(f"        {r['snippet'][:200].replace(chr(10), ' ')}...")
        print()

        if writer:
            company_id = writer.get_company_id(ticker)
            if company_id:
                avg_score = round(sum(scores) / len(scores), 3)
                writer.write_run(
                    company_id,
                    test_name,
                    question,
                    chunk_ids,
                    avg_score,
                    notes="retrieval_score = mean keyword-overlap across returned chunks (manual-review proxy, not a real relevance metric).",
                )
            else:
                print(f"    (skipped DB write: no company found for ticker '{ticker}')\n")

    if writer:
        writer.close()

    print(
        "Note: kw_overlap is a crude manual-review aid (fraction of expected_keywords found "
        "in the snippet), not a real relevance metric. faithfulness_score is not computed by "
        "this script -- review answers from /research/ask manually and update the corresponding "
        "EvaluationRun row if you want to track it."
    )
    return 0


if __name__ == "__main__":
    sys.exit(main())
