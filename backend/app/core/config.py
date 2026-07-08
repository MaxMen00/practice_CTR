from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore",
    )

    app_name: str = "Cost Operations Analytics"
    app_version: str = "0.1.0"
    database_url: str = "postgresql://cost_user:cost_password@db:5432/cost_analytics"
    default_hourly_rate: float = 1000.0
    cors_origins: list[str] = [
        "http://localhost:5173",
        "http://127.0.0.1:5173",
    ]


settings = Settings()
