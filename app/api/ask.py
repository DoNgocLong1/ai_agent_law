"""POST /ask: trả lời câu hỏi, stream kết quả qua SSE."""

from typing import Annotated

from fastapi import APIRouter, Depends

from app.rag.pipeline import Pipeline, get_pipeline
from app.services.chat import AnswerResponse, SendReqest, sendQuestion
from app.services.stream import AskRequest, stream

router = APIRouter()


@router.post("/ask")
async def ask(req: AskRequest, pipeline: Annotated[Pipeline, Depends(get_pipeline)]):
    return await stream(req, pipeline)


@router.post("/send", response_model=AnswerResponse)
async def send(req: SendReqest):
    return await sendQuestion(req.question)
