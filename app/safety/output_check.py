"""Kiểm tra câu trả lời trước khi trả cho người dùng."""
from app.rag.generator import invalid_citations


def check_answer(answer: str, n_sources: int) -> list[str]:
    problems = []
    if bad := invalid_citations(answer, n_sources):
        problems.append(f"Trích dẫn không tồn tại: {bad}")
    if n_sources and "[" not in answer:
        problems.append("Câu trả lời không có trích dẫn")
    return problems
