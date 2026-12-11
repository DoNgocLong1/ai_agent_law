"""POST /feedback: người dùng đánh giá câu trả lời."""
import logging

from fastapi import APIRouter
from pydantic import BaseModel, Field

router = APIRouter()
logger = logging.getLogger(__name__)


class Feedback(BaseModel):
    trace_id: str
    score: int = Field(ge=-1, le=1)  # -1 tệ, 0 bình thường, 1 tốt
    comment: str = ""


@router.post("/feedback")
async def feedback(fb: Feedback):
    # TODO: gửi score lên Langfuse theo trace_id
    logger.info("feedback %s", fb.model_dump())
    return {"status": "received"}
