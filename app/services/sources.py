import hashlib
import re
from functools import lru_cache
from pathlib import Path

from app.config import get_settings
from app.rag.retriever import Chunk
from pydantic import BaseModel, Field

CITATION_RE = re.compile(r"\[(\d+)\]")


class Source(BaseModel):
    doc_id: str
    file_name: str
    url: str
    articles: list[str] = Field(default_factory=list)
    citations: list[int] = Field(default_factory=list)  # các số [n] trỏ tới file này


def doc_id(source_name: str) -> str:
    return hashlib.sha1(source_name.encode("utf-8")).hexdigest()[:12]


@lru_cache
def file_registry() -> dict[str, Path]:
    list_path = Path(get_settings().data_dir)
    return {
        doc_id(f.name): f
        for f in list_path.iterdir()
        if f.is_file() and not f.name.startswith(".")
    }


def cited_numbers(answer: str) -> list[int]:
    return sorted({int(n) for n in CITATION_RE.findall(answer)})


def collect_sources(answer: str, chunks: list[Chunk]) -> list[Source]:
    files = file_registry()
    by_file: dict[str, Source] = {}
    for n in cited_numbers(answer):
        if not 1 <= n <= len(chunks):
            continue
        chunk = chunks[n - 1]
        name = Path(chunk.source).name
        id = doc_id(name)
        if id not in files:
            continue
        src = by_file.setdefault(
            id, Source(doc_id=id, file_name=name, url=f"/files/{id}")
        )
        src.citations.append(n)
        if chunk.article and chunk.article not in src.articles:
            src.articles.append(chunk.article)
            src.articles.append(chunk.article)
    return list(by_file.values())
