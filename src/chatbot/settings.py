from pathlib import Path

from pydantic import Field
from pydantic_settings import BaseSettings, SettingsConfigDict

BASE_DIR = Path(__file__).resolve().parent.parent.parent


class Settings(BaseSettings):
    # Required variables (missing or empty values raise ValidationError)
    gemini_api_key: str = Field(min_length=1)
    weather_api_key: str = Field(min_length=1)

    # Optional variable with a default fallback
    gemini_model: str = Field(min_length=1)
    server: str = Field(min_length=1)
    mcp_port: int = Field(ge=1, le=65535)
    chroma_host: str = Field(min_length=1)
    chroma_port: int = Field(ge=1, le=65535)
    chroma_ssl: bool = False
    chroma_collection: str = Field(min_length=1)
    vector_db: str = Field(min_length=1)
    rag_chunk_size: int = Field(ge=1, le=65535)
    rag_chunk_overlap: int = Field(ge=1, le=65535)
    postgres_url: str = Field(min_length=1)
    pgvector_table: str = Field(
        min_length=1,
        pattern=r"^[A-Za-z_][A-Za-z0-9_]*$",
    )
    embedding_dims: int = Field(ge=1, le=65535)
    model_config = SettingsConfigDict(
        env_file=BASE_DIR / ".env",
        env_file_encoding="utf-8",
        extra="ignore",  # Ignore unrelated OS environment variables
    )


# Instantiating immediately validates all variables on startup
settings = Settings()
