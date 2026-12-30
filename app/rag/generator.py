"""Gọi LLM với ngữ cảnh đã tìm được, ghép nguồn, kiểm tra trích dẫn."""

import json
import re
from collections.abc import AsyncIterator
from pathlib import Path

from anthropic.types import (
    Message,
    MessageParam,
    ParsedMessage,
    ToolParam,
    ToolResultBlockParam,
    ToolUseBlock,
)
from pydantic import BaseModel

from app.agent.tools import calc_overtime_pay, calc_severance, list_tool, search_docs
from app.llm.client import LLMClient
from app.rag.retriever import Chunk

PROMPTS_DIR = Path(__file__).resolve().parents[2] / "prompts"
TOOLS = {
    t.SPEC["name"]: t
    for t in (search_docs, calc_severance, calc_overtime_pay, list_tool)
}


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


def run_tool(block: ToolUseBlock) -> ToolResultBlockParam:

    try:
        output = TOOLS[block.name].run(**block.input)
    except (TypeError, ValueError) as e:
        return {
            "type": "tool_result",
            "tool_use_id": block.id,
            "content": str(e),
            "is_error": True,
        }
    return {
        "type": "tool_result",
        "tool_use_id": block.id,
        "content": json.dumps(output, ensure_ascii=False),
    }


class Generator:
    def __init__(self, llm: LLMClient, prompt_name: str = "answer_v3"):
        self.llm = llm
        self.system = load_prompt(prompt_name)

    async def stream(
        self,
        question: str,
        chunks: list[Chunk],
        history: list[MessageParam],
        max_steps: int = 3,
    ) -> AsyncIterator[str]:
        user = f"<nguon>\n{format_context(chunks)}\n</nguon>\n\nCâu hỏi: {question}"
        messages = [*history, {"role": "user", "content": user}]
        tools = [tool.SPEC for tool in TOOLS.values()]
        for _ in range(max_steps):
            async with self.llm.stream(
                system=self.system,
                messages=messages,
                tools=tools,
            ) as stream:
                async for text in stream.text_stream:
                    yield text
                final = await stream.get_final_message()
                if final.stop_reason != "tool_use":
                    return
                messages.append({"role": "assistant", "content": final.content})
                messages.append(
                    {
                        "role": "user",
                        "content": [
                            run_tool(b) for b in final.content if b.type == "tool_use"
                        ],
                    }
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
