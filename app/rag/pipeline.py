"""Workflow: viết lại câu hỏi → tìm → trả lời."""

import logging
from collections.abc import AsyncIterator
from functools import lru_cache

from anthropic import APIError
from anthropic.types import Message, MessageParam, ParsedMessage, ToolParam
from pydantic import BaseModel

from app.config import get_settings
from app.llm.client import LLMClient
from app.rag.generator import Generator, load_prompt
from app.rag.retriever import Retriever, get_retriever
from app.safety.pii import mask_pii
from app.services.sources import Source, collect_sources

logger = logging.getLogger(__name__)


class Pipeline:
    def __init__(self, retriever: Retriever, generator: Generator):
        self.retriever = retriever
        self.generator = generator
        self.rewrite_promps = load_prompt("rewrite_v1")

    async def rewrite(self, question: str, history: list[MessageParam]) -> str:
        # TODO: dùng LLM viết lại câu hỏi (bổ sung ngữ cảnh hội thoại, chuẩn hóa thuật ngữ)
        if len(history) == 0:
            return question.strip()
        convo = "\n".join(
            f"{'Người dùng' if m['role'] == 'user' else 'Trợ lý'}: {str(m['content'])[:500]}"
            for m in history[-4:]
        )
        try:
            response = await self.generator.llm.create(
                system=self.rewrite_promps,
                messages=[
                    {
                        "role": "user",
                        "content": f"<lich_su>\n{convo}\n</lich_su>\n\nCâu hỏi mới: {question}",
                    }
                ],
                tools=[],
            )
            rewriten = "".join(
                content.text for content in response.content if content.type == "text"
            ).strip()
            print(f"history: {history}")
            print(f"rewriten: {rewriten}")
            return rewriten if rewriten else question

        except APIError:
            logger.warning("Viết lại câu hỏi thất bại, dùng câu hỏi gốc", exc_info=True)
            return question

    async def stream(
        self, question: str, history: list[MessageParam]
    ) -> AsyncIterator[str | list[Source]]:
        question = mask_pii(question)
        chunks = self.retriever.search(await self.rewrite(question, history))
        parts: list[str] = []
        async for text in self.generator.stream(question, chunks, history):
            parts.append(text)
            yield text
        if sources := collect_sources("".join(parts), chunks):
            yield sources

    async def create(self, question: str, tools: list[ToolParam]) -> Message:
        question = mask_pii(question)
        chunks = self.retriever.search(await self.rewrite(question, []))
        return await self.generator.create(question, chunks, tools)

    async def parse[T: BaseModel](
        self, question: str, tools: list[ToolParam], output_format: type[T]
    ) -> ParsedMessage[T]:
        question = mask_pii(question)
        chunks = self.retriever.search(await self.rewrite(question, []))
        return await self.generator.parse(question, chunks, tools, output_format)


@lru_cache
def get_pipeline() -> Pipeline:
    settings = get_settings()
    return Pipeline(get_retriever(), Generator(LLMClient(settings)))
