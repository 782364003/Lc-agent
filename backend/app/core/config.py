from functools import lru_cache
from pathlib import Path

from pydantic import Field
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", env_file_encoding="utf-8", extra="ignore")

    app_env: str = "development"
    app_host: str = "127.0.0.1"
    app_port: int = 8000
    database_url: str = "sqlite:///./lc_agent.db"
    vector_db_path: Path = Path("./.data/lancedb")

    model_provider: str = "openai_compatible"
    model_base_url: str = "https://api.openai.com/v1"
    model_api_key: str = Field(default="replace-me", alias="MODEL_API_KEY")
    model_name: str = "gpt-4.1-mini"
    embedding_model: str = "text-embedding-3-small"
    model_timeout_seconds: int = 60
    model_max_retries: int = 3

    cli_allowed_commands: str = "git,python,node,npm"
    cli_allowed_workdirs: str = "."
    cli_timeout_seconds: int = 30

    @property
    def allowed_commands(self) -> list[str]:
        return [value.strip() for value in self.cli_allowed_commands.split(",") if value.strip()]

    @property
    def allowed_workdirs(self) -> list[Path]:
        return [Path(value.strip()).resolve() for value in self.cli_allowed_workdirs.split(",") if value.strip()]


@lru_cache
def get_settings() -> Settings:
    settings = Settings()
    settings.vector_db_path.mkdir(parents=True, exist_ok=True)
    return settings

