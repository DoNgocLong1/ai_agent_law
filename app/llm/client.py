"""Bọc Anthropic SDK: retry, timeout."""

import logging
from collections.abc import AsyncIterator

from anthropic import AsyncAnthropic
from anthropic.types import MessageParam, ParsedMessage, ToolParam
from pydantic import BaseModel

from app.config import Settings

logger = logging.getLogger(__name__)


class LLMClient:
    def __init__(self, settings: Settings):
        self.settings = settings
        self.client = AsyncAnthropic(
            api_key=settings.anthropic_api_key or None,
            timeout=settings.llm_timeout,
            max_retries=settings.llm_max_retries,
        )

    def _max_tokens(self, max_tokens: int | None) -> int:
        return max_tokens or self.settings.max_tokens

    @staticmethod
    def _warn_if_truncated(stop_reason: str | None, max_tokens: int) -> None:
        if stop_reason == "max_tokens":
            logger.warning("Output bị cắt vì chạm max_tokens=%d", max_tokens)

    async def create(
        self,
        system: str,
        messages: list[MessageParam],
        tools: list[ToolParam],
        max_tokens: int | None = None,
    ):
        max_tokens = self._max_tokens(max_tokens)
        resp = await self.client.messages.create(
            model=self.settings.model,
            max_tokens=max_tokens,
            system=system,
            messages=messages,
            tools=tools,
        )
        self._warn_if_truncated(resp.stop_reason, max_tokens)
        return resp

    async def parse[T: BaseModel](
        self,
        system: str,
        messages: list[MessageParam],
        tools: list[ToolParam],
        output_format: type[T],
        max_tokens: int | None = None,
    ) -> ParsedMessage[T]:
        max_tokens = self._max_tokens(max_tokens)
        resp = await self.client.messages.parse(
            model=self.settings.model,
            max_tokens=max_tokens,
            system=system,
            messages=messages,
            tools=tools,
            output_format=output_format,
        )
        self._warn_if_truncated(resp.stop_reason, max_tokens)
        return resp

    async def stream(
        self, system: str, messages: list[MessageParam], max_tokens: int | None = None
    ) -> AsyncIterator[str]:
        """Dùng khi cần stream câu trả lời từ Claude (vd. /ask qua SSE)."""
        max_tokens = self._max_tokens(max_tokens)
        async with self.client.messages.stream(
            model=self.settings.model,
            max_tokens=max_tokens,
            system=system,
            messages=messages,
        ) as stream:
            async for text in stream.text_stream:
                yield text
            final = await stream.get_final_message()
            self._warn_if_truncated(final.stop_reason, max_tokens)
