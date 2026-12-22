from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    # These defaults are used by Docker Compose.
    # Compose supplies the same values explicitly to the application container.
    db_host: str = "db"
    db_port: int = 5432
    db_name: str = "anatapp"
    db_user: str = "anatapp"
    db_password: str = "anatapp_internal_only_password"

    # The only value users need to provide in their .env file.
    ai_api_key: str

    @property
    def DATABASE_URL_asyncpg(self) -> str:
        return (
            f"postgresql+asyncpg://{self.db_user}:{self.db_password}"
            f"@{self.db_host}:{self.db_port}/{self.db_name}"
        )

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore",
    )


settings = Settings()
