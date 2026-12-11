"""Tracing (Langfuse), log token và chi phí."""
import logging

from app.config import get_settings

logger = logging.getLogger("usage")


def tracing_enabled() -> bool:
    s = get_settings()
    return bool(s.langfuse_public_key and s.langfuse_secret_key)


def log_usage(model: str, input_tokens: int, output_tokens: int) -> None:
    # TODO: gửi lên Langfuse khi tracing_enabled(), tính chi phí theo bảng giá model
    logger.info("model=%s input_tokens=%d output_tokens=%d", model, input_tokens, output_tokens)
