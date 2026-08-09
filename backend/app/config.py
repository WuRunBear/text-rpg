from functools import lru_cache

from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", env_file_encoding="utf-8")

    llm_base_url: str = "https://api.deepseek.com/v1"
    llm_api_key: str = ""
    llm_model: str = "deepseek-chat"
    llm_temperature: float = 0.8
    llm_max_tokens: int = 2048

    state_update_enabled: bool = True
    state_update_model: str = ""

    admin_username: str = "admin"
    admin_password: str = ""
    jwt_secret: str = "dev-secret-change-me"
    jwt_expire_minutes: int = 720

    host: str = "0.0.0.0"
    port: int = 8000
    cors_origins: list[str] = ["http://localhost:5173", "http://localhost:5174"]

    data_dir: str = "app/data"

    max_context_tokens: int = 4096
    summary_threshold_tokens: int = 3000
    summary_chunk_messages: int = 10
    scan_depth: int = 4

    import_max_characters: int = 6
    import_max_lore_entries: int = 8


@lru_cache
def get_settings() -> Settings:
    return Settings()
