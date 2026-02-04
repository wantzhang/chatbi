from functools import lru_cache
from typing import Literal
from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    DEEPSEEK_BASE_URL: str = ""
    DEEPSEEK_API_KEY: str = ""
    OPENAI_BASE_URL: str = ""
    OPENAI_API_KEY: str = ""
    MODEL_NAME: str = "deepseek-chat"
    EMBEDDING_MODE: Literal["openai", "mock"] = "mock"
    INDEX_DIR: str = "./data/index"
    ALLOWED_INGEST_ROOT: str = "./data/docs"
    LOG_LEVEL: str = "INFO"
    PROVIDER_ORDER: str = "deepseek,openai,mock"
    ENABLE_FAILOVER: bool = True
    MAX_RETRIES: int = 1
    API_KEYS: str = ""
    ALLOW_ANON: bool = True
    RATE_LIMIT_WINDOW_SEC: int = 60
    RATE_LIMIT_MAX_REQUESTS: int = 120
    PROMPT_NAME: str = "default"
    BLOCKED_TERMS: str = ""
    SESSIONS_DB_PATH: str = "./data/sessions.db"

    class Config:
        env_file = ".env"
        env_file_encoding = "utf-8"


@lru_cache(maxsize=1)
def get_settings() -> Settings:
    return Settings()
