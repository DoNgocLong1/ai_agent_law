"""Bọc Anthropic SDK: retry, timeout, fallback sang Ollama."""
import json
import logging
from collections.abc import AsyncIterator

import httpx
from anthropic import APIError, AsyncAnthropic
from anthropic.types import MessageParam, ToolParam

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

    async def create(self, system: str, messages: list[MessageParam], tools: list[ToolParam]):
        return await self.client.messages.create(
            model=self.settings.model,
            max_tokens=self.settings.max_tokens,
            system=system,
            messages=messages,
            tools=tools,
        )

    async def stream(self, system: str, messages: list[MessageParam]) -> AsyncIterator[str]:
        try:
            async with self.client.messages.stream(
                model=self.settings.model,
                max_tokens=self.settings.max_tokens,
                system=system,
                messages=messages,
            ) as stream:
                async for text in stream.text_stream:
                    yield text
        except APIError:
            logger.exception("Anthropic lỗi, chuyển sang Ollama")
            async for text in self._ollama_stream(system, messages):
                yield text

    async def _ollama_stream(self, system: str, messages: list[MessageParam]) -> AsyncIterator[str]:
        payload = {
            "model": self.settings.ollama_model,
            "messages": [{"role": "system", "content": system}, *messages],
            "stream": True,
        }
        async with (
            httpx.AsyncClient(timeout=self.settings.llm_timeout) as client,
            client.stream("POST", f"{self.settings.ollama_url}/api/chat", json=payload) as resp,
        ):
            async for line in resp.aiter_lines():
                if line:
                    yield json.loads(line).get("message", {}).get("content", "")
