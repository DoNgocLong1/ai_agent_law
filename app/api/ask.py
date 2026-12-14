"""POST /ask: trả lời câu hỏi, stream kết quả qua SSE."""

import json
from collections.abc import AsyncIterator
from typing import Annotated

from fastapi import APIRouter, Depends
from fastapi.responses import StreamingResponse
from pydantic import BaseModel

from app.rag.pipeline import Pipeline, get_pipeline
from app.services.chat import AnswerResponse, sendQuestion

router = APIRouter()


class AskRequest(BaseModel):
    question: str


async def _sse(chunks: AsyncIterator[str]) -> AsyncIterator[str]:
    async for chunk in chunks:
        # Mã hóa JSON để "\n" trong text không phá định dạng SSE; FE dùng JSON.parse
        yield f"data: {json.dumps(chunk, ensure_ascii=False)}\n\n"
    yield "event: done\ndata: \n\n"


@router.post("/ask")
async def ask(req: AskRequest, pipeline: Annotated[Pipeline, Depends(get_pipeline)]):
    return StreamingResponse(
        _sse(pipeline.stream(req.question)), media_type="text/event-stream"
    )


@router.post("/send", response_model=AnswerResponse)
async def send(req: AskRequest):
    return await sendQuestion(req.question)
