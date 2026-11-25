from functools import lru_cache
from pydantic_settings import BaseSettings, SettingsConfigDict

class Settings(BaseSettings):
    app_name: str = "AutoAPI"
    database_url: str = "sqlite:///./autoapi.db"
    output_dir: str = "outputs"
    input_dir: str = "data/incoming"
    schedule_enabled: bool = False
    schedule_interval_minutes: int = 60
    external_api_url: str = "https://jsonplaceholder.typicode.com/posts"
    external_api_token: str | None = None
    notification_webhook_url: str | None = None
    smtp_host: str | None = None
    smtp_port: int = 587
    smtp_username: str | None = None
    smtp_password: str | None = None
    email_from: str | None = None
    email_to: str | None = None

    model_config = SettingsConfigDict(env_file=".env", env_file_encoding="utf-8", extra="ignore")

@lru_cache
def get_settings() -> Settings:
    return Settings()
