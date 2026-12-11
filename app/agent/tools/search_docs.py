"""Tool: tìm điều luật liên quan."""
from anthropic.types import ToolParam

from app.config import get_settings
from app.rag.retriever import Retriever

SPEC: ToolParam = {
    "name": "search_docs",
    "description": "Tìm các điều luật lao động liên quan đến câu hỏi. Trả về đoạn văn bản kèm nguồn.",
    "input_schema": {
        "type": "object",
        "properties": {"query": {"type": "string", "description": "Nội dung cần tìm"}},
        "required": ["query"],
    },
}

_retriever: Retriever | None = None


def run(query: str) -> list[dict]:
    global _retriever
    _retriever = _retriever or Retriever(get_settings())
    return [{"source": c.source, "article": c.article, "text": c.text} for c in _retriever.search(query)]
