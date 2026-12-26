from pydantic_settings import BaseSettings, SettingsConfigDict
from sqlalchemy.engine import URL


class Settings(BaseSettings):
    ai_api_key: str


    db_port: int
    db_host: str
    db_name: str 
    postgres_user: str 
    postgres_password: str
    base_url: str
    model_config = SettingsConfigDict(
        env_file=".env",
        extra="ignore",
    )

    @property
    def database_url(self) -> str:
        return URL.create(
            drivername="postgresql+asyncpg",
            username=self.postgres_user,
            password=self.postgres_password,
            port=self.db_port,
            host=self.db_host,
            database=self.db_name,
        ).render_as_string(hide_password=False)


settings = Settings()