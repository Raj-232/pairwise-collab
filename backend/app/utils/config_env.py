from pydantic import Field, ConfigDict, field_validator
from pydantic_settings import BaseSettings
from typing import List

class ConfigEnv(BaseSettings):
    """Application level configuration loaded from environment."""

    model_config = ConfigDict(env_file=".env", extra="allow")

    app_name: str = Field(default="pairwise-collab", alias="APP_NAME")
    api_root_path: str = Field(default="/api/v1", alias="API_ROOT_PATH")
    allowed_origins: List[str] = Field(
        default_factory=lambda: ["http://localhost:5173"],
        alias="ALLOWED_ORIGINS",
    )
    database_url: str = Field(
        default="sqlite+aiosqlite:///./pair_programming.db", alias="DATABASE_URL"
    )
    sqlalchemy_echo: bool = Field(default=False, alias="SQLALCHEMY_ECHO")
    autocomplete_delay_ms: int = Field(default=600, alias="AUTOCOMPLETE_DELAY_MS")

    @field_validator("allowed_origins", mode="before")
    @classmethod
    def split_origins(cls, value):
        if isinstance(value, str):
            return [origin.strip() for origin in value.split(",") if origin.strip()]
        return value