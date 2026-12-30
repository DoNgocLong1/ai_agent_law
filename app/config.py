"""Cấu hình đọc từ .env (pydantic-settings)."""

from functools import lru_cache

from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", extra="ignore")

    # LLM
    anthropic_api_key: str = ""
    model: str = "claude-haiku-5-5"
    max_tokens: int = 2048
    llm_timeout: float = 60.0
    llm_max_retries: int = 3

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
    # Dữ liệu gốc (dùng cho tải file nguồn)
    data_dir: str = "data"


@lru_cache
def get_settings() -> Settings:
    return Settings()
