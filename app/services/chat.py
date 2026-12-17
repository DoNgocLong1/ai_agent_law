from app.rag.pipeline import get_pipeline
from pydantic import BaseModel, Field


class SendReqest(BaseModel):
    question: str = Field(description="Câu hỏi", max_length=1000)


class AnswerResponse(BaseModel):
    content: str = Field(description="Câu trả lời")
    source: str = Field(description="Nguồn")


def parse_llm_chat_output(text: str) -> AnswerResponse:
    text = text.strip()
    text = text.removeprefix("```json").removeprefix("```").removesuffix("```").strip()
    return AnswerResponse.model_validate_json(text)


async def sendQuestion(question: str) -> AnswerResponse:
    msg = await get_pipeline().parse(question, [], AnswerResponse)
    if msg.parsed_output is None:
        raise ValueError(
            f"LLM không trả về output hợp lệ (stop_reason={msg.stop_reason})"
        )
    return msg.parsed_output
