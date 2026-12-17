"""Gọi LLM với ngữ cảnh đã tìm được, ghép nguồn, kiểm tra trích dẫn."""

import re
from collections.abc import AsyncIterator
from pathlib import Path

from anthropic.types import Message, MessageParam, ParsedMessage, ToolParam
from pydantic import BaseModel

from app.llm.client import LLMClient
from app.rag.retriever import Chunk

PROMPTS_DIR = Path(__file__).resolve().parents[2] / "prompts"


def load_prompt(name: str) -> str:
    return (PROMPTS_DIR / f"{name}.md").read_text(encoding="utf-8")


def format_context(chunks: list[Chunk]) -> str:
    return "\n\n".join(
        f"[{i}] {c.source} - {c.article}\n{c.text}"
        for i, c in enumerate(chunks, start=1)
    )


def invalid_citations(answer: str, n_sources: int) -> list[int]:
    """Trả về các số trích dẫn [n] không khớp với nguồn nào."""
    cited = {int(n) for n in re.findall(r"\[(\d+)\]", answer)}
    return sorted(n for n in cited if not 1 <= n <= n_sources)


class Generator:
    def __init__(self, llm: LLMClient, prompt_name: str = "answer_v3"):
        self.llm = llm
        self.system = load_prompt(prompt_name)

    def stream(
        self, question: str, chunks: list[Chunk], history: list[MessageParam]
    ) -> AsyncIterator[str]:
        user = f"<nguon>\n{format_context(chunks)}\n</nguon>\n\nCâu hỏi: {question}"
        return self.llm.stream(
            system=self.system, messages=[*history, {"role": "user", "content": user}]
        )

    async def create(
        self, question: str, chunks: list[Chunk], tools: list[ToolParam]
    ) -> Message:
        user = f"<nguon>\n{format_context(chunks)}\n</nguon>\n\nCâu hỏi: {question}"
        return await self.llm.create(
            system=self.system,
            messages=[{"role": "user", "content": user}],
            tools=tools,
        )

    async def parse[T: BaseModel](
        self,
        question: str,
        chunks: list[Chunk],
        tools: list[ToolParam],
        output_format: type[T],
    ) -> ParsedMessage[T]:
        user = f"<nguon>\n{format_context(chunks)}\n</nguon>\n\nCâu hỏi: {question}"
        return await self.llm.parse(
            system=self.system,
            messages=[{"role": "user", "content": user}],
            tools=tools,
            output_format=output_format,
        )
