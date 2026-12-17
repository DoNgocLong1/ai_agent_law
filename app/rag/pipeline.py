"""Workflow: viết lại câu hỏi → tìm → trả lời."""

from collections.abc import AsyncIterator
from functools import lru_cache

from anthropic.types import Message, MessageParam, ParsedMessage, ToolParam
from pydantic import BaseModel

from app.config import get_settings
from app.llm.client import LLMClient
from app.rag.generator import Generator
from app.rag.retriever import Retriever, get_retriever
from app.safety.pii import mask_pii


class Pipeline:
    def __init__(self, retriever: Retriever, generator: Generator):
        self.retriever = retriever
        self.generator = generator

    def rewrite(self, question: str) -> str:
        # TODO: dùng LLM viết lại câu hỏi (bổ sung ngữ cảnh hội thoại, chuẩn hóa thuật ngữ)
        return question.strip()

    async def stream(
        self, question: str, history: list[MessageParam]
    ) -> AsyncIterator[str]:
        question = mask_pii(question)
        print(f"history: {history}")
        chunks = self.retriever.search(self.rewrite(question))
        async for text in self.generator.stream(question, chunks, history):
            yield text

    async def create(self, question: str, tools: list[ToolParam]) -> Message:
        question = mask_pii(question)
        chunks = self.retriever.search(self.rewrite(question))
        return await self.generator.create(question, chunks, tools)

    async def parse[T: BaseModel](
        self, question: str, tools: list[ToolParam], output_format: type[T]
    ) -> ParsedMessage[T]:
        question = mask_pii(question)
        chunks = self.retriever.search(self.rewrite(question))
        return await self.generator.parse(question, chunks, tools, output_format)


@lru_cache
def get_pipeline() -> Pipeline:
    settings = get_settings()
    return Pipeline(get_retriever(), Generator(LLMClient(settings)))
