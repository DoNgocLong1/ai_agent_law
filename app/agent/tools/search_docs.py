"""Tool: tìm điều luật liên quan."""

from anthropic.types import ToolParam

from app.rag.retriever import get_retriever

SPEC: ToolParam = {
    "name": "search_docs",
    "description": "Tìm các điều luật lao động liên quan đến câu hỏi. Trả về đoạn văn bản kèm nguồn.",
    "input_schema": {
        "type": "object",
        "properties": {"query": {"type": "string", "description": "Nội dung cần tìm"}},
        "required": ["query"],
    },
}


def run(query: str) -> list[dict]:
    _retriever = get_retriever()
    return [
        {"source": c.source, "article": c.article, "text": c.text}
        for c in _retriever.search(query)
    ]
