"""Bọc Anthropic SDK: retry, timeout."""
from collections.abc import AsyncIterator

from anthropic import AsyncAnthropic
from anthropic.types import MessageParam, ToolParam

from app.config import Settings


class LLMClient:
    def __init__(self, settings: Settings):
        self.settings = settings
        self.client = AsyncAnthropic(
            api_key=settings.anthropic_api_key or None,
            timeout=settings.llm_timeout,
            max_retries=settings.llm_max_retries,
        )

    async def create(self, system: str, messages: list[MessageParam], tools: list[ToolParam]):
        return await self.client.messages.create(
            model=self.settings.model,
            max_tokens=self.settings.max_tokens,
            system=system,
            messages=messages,
            tools=tools,
        )

    async def stream(self, system: str, messages: list[MessageParam]) -> AsyncIterator[str]:
        """Dùng khi cần stream câu trả lời từ Claude (vd. /ask qua SSE)."""
        async with self.client.messages.stream(
            model=self.settings.model,
            max_tokens=self.settings.max_tokens,
            system=system,
            messages=messages,
        ) as stream:
            async for text in stream.text_stream:
                yield text
