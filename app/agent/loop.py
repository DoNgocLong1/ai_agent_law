"""Vòng lặp agent dùng tool, có giới hạn số vòng."""
import json

from anthropic.types import MessageParam, ToolResultBlockParam

from app.agent.tools import calc_overtime_pay, calc_severance, search_docs
from app.config import Settings
from app.llm.client import LLMClient

TOOLS = {t.SPEC["name"]: t for t in (search_docs, calc_severance, calc_overtime_pay)}


class AgentLoop:
    def __init__(self, llm: LLMClient, settings: Settings, system: str = ""):
        self.llm = llm
        self.max_steps = settings.max_agent_steps
        self.system = system

    async def run(self, question: str) -> str:
        messages: list[MessageParam] = [{"role": "user", "content": question}]
        tool_specs = [t.SPEC for t in TOOLS.values()]

        for _ in range(self.max_steps):
            resp = await self.llm.create(system=self.system, messages=messages, tools=tool_specs)
            if resp.stop_reason != "tool_use":
                return "".join(b.text for b in resp.content if b.type == "text")

            messages.append({"role": "assistant", "content": resp.content})
            results: list[ToolResultBlockParam] = []
            for block in resp.content:
                if block.type != "tool_use":
                    continue
                try:
                    output = TOOLS[block.name].run(**block.input)
                    results.append({"type": "tool_result", "tool_use_id": block.id, "content": json.dumps(output, ensure_ascii=False)})
                except Exception as e:  # noqa: BLE001 - trả lỗi cho model tự xử lý
                    results.append({"type": "tool_result", "tool_use_id": block.id, "content": str(e), "is_error": True})
            messages.append({"role": "user", "content": results})

        return "Xin lỗi, tôi chưa thể trả lời câu hỏi này trong giới hạn số bước cho phép."
