from functools import lru_cache
from pathlib import Path

from pydantic_settings import BaseSettings
import os
from dotenv import load_dotenv
from openai import OpenAI

load_dotenv()


def get_openai_client() -> OpenAI:
    return OpenAI(
        api_key=os.getenv("OPENAI_API_KEY") or os.getenv("LLM_API_KEY"),
        base_url=os.getenv("LLM_BASE_URL") or None
    )


class Settings(BaseSettings):
    llm_base_url: str | None = os.getenv("LLM_BASE_URL")
    llm_api_key: str | None = os.getenv("LLM_API_KEY")
    llm_model: str | None = os.getenv("LLM_MODEL")
    generator_mode: str | None = os.getenv("GENERATOR_MODE")
    data_dir: Path = Path(os.getenv("DATA_DIR", "./data"))
    vector_db_path: Path = Path(os.getenv("VECTOR_DB_PATH", "./storage/vector_index.json"))
    log_path: Path = Path(os.getenv("LOG_PATH", "./logs/app.jsonl"))
    top_k: int = 4
    max_context_chars: int = 5000
    idr_per_usd: float = 17845.0
    input_usd_per_1m_tokens: float = 0.10
    output_usd_per_1m_tokens: float = 0.40

    @property
    def data_path(self) -> Path:
        return self.data_dir

    @property
    def vector_path(self) -> Path:
        return self.vector_db_path

    @property
    def app_log_path(self) -> Path:
        return self.log_path


@lru_cache
def get_settings() -> Settings:
    return Settings()


settings = get_settings()
