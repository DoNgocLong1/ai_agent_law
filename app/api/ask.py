"""POST /ask: trả lời câu hỏi, stream kết quả qua SSE."""
from collections.abc import AsyncIterator
from typing import Annotated

from fastapi import APIRouter, Depends
from fastapi.responses import StreamingResponse
from pydantic import BaseModel

from app.rag.pipeline import Pipeline, get_pipeline

router = APIRouter()


class AskRequest(BaseModel):
    question: str


async def _sse(chunks: AsyncIterator[str]) -> AsyncIterator[str]:
    async for chunk in chunks:
        yield f"data: {chunk}\n\n"
    yield "event: done\ndata: \n\n"


@router.post("/ask")
async def ask(req: AskRequest, pipeline: Annotated[Pipeline, Depends(get_pipeline)]):
    return StreamingResponse(_sse(pipeline.stream(req.question)), media_type="text/event-stream")
