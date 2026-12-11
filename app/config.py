"""Cấu hình đọc từ .env (pydantic-settings)."""
from functools import lru_cache

from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", extra="ignore")

    # LLM
    anthropic_api_key: str = ""
    model: str = "claude-sonnet-5-5"
    max_tokens: int = 2048
    llm_timeout: float = 60.0
    llm_max_retries: int = 3

    # Fallback khi Anthropic lỗi
    ollama_url: str = "http://localhost:11434"
    ollama_model: str = "qwen2.5:7b"

    # Vector DB
    qdrant_url: str = "http://localhost:6333"
    qdrant_collection: str = "luat_lao_dong"
    embedding_model: str = "BAAI/bge-m3"
    top_k: int = 5

    # Agent
    max_agent_steps: int = 5

    # Observability (để trống = tắt)
    langfuse_public_key: str = ""
    langfuse_secret_key: str = ""
    langfuse_host: str = "https://cloud.langfuse.com"


@lru_cache
def get_settings() -> Settings:
    return Settings()
