"""Đo hit@k của retriever trên evals/datasets/rag_eval.csv.

Chạy: uv run python -m evals.retrieval_eval
"""

import csv
import json
from datetime import datetime
from pathlib import Path

from app.rag.retriever import get_retriever

DATASET = Path("evals/datasets/rag_eval.csv")
RESULTS = Path("evals/results")


def main(k: int = 5) -> None:
    retriever = get_retriever()
    rows = [
        r
        for r in csv.DictReader(DATASET.open(encoding="utf-8"))
        if r["expected_article"]
    ]
    hits = []
    for r in rows:
        chunks = retriever.search(r["question"], top_k=k)
        hit = any(
            Path(c.source).name == r["expected_source"]
            and c.article == r["expected_article"]
            for c in chunks
        )
        hits.append({"id": r["id"], "hit": hit})

    score = sum(h["hit"] for h in hits) / len(hits)
    print(f"hit@{k} = {score:.2%} ({len(hits)} câu)")
    out = RESULTS / f"retrieval_{datetime.now():%Y%m%d_%H%M%S}.json"
    out.write_text(
        json.dumps(
            {"k": k, "score": score, "details": hits}, ensure_ascii=False, indent=2
        )
    )


if __name__ == "__main__":
    main()
