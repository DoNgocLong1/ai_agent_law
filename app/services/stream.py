import json
from collections.abc import AsyncIterator
from typing import Literal

from anthropic.types import MessageParam
from app.rag.pipeline import Pipeline
from app.services.sources import Source
from fastapi.responses import StreamingResponse
from pydantic import BaseModel, Field


class ChatMessage(BaseModel):
    role: Literal["user", "assistant"]
    content: str = Field(min_length=1, max_length=4000)

    def to_param(self) -> MessageParam:
        if self.role == "user":
            return {"role": "user", "content": self.content}
        return {"role": "assistant", "content": self.content}


class AskRequest(BaseModel):
    question: str = Field(min_length=1, max_length=1000)
    history: list[ChatMessage] = Field(default=[], max_length=20)


async def _sse(events: AsyncIterator[str | list[Source]]) -> AsyncIterator[str]:
    async for event in events:
        if isinstance(event, str):
            # Mã hóa JSON để "\n" trong text không phá định dạng SSE; FE dùng JSON.parse
            yield f"data: {json.dumps(event, ensure_ascii=False)}\n\n"
        else:
            payload = json.dumps(
                [string.model_dump() for string in event], ensure_ascii=False
            )
            yield f"event: sources\ndata: {payload}\n\n"
    yield "event: done\ndata: \n\n"


async def stream(req: AskRequest, pipeline: Pipeline):
    history = [h.to_param() for h in req.history]
    return StreamingResponse(
        _sse(pipeline.stream(req.question, history)), media_type="text/event-stream"
    )
