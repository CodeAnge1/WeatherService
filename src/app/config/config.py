from pydantic import Field, SecretStr
from pydantic_settings import BaseSettings, SettingsConfigDict
from sqlalchemy import URL


class DevConfig(BaseSettings):
    user: str = Field(alias="DB_USER")
    password: SecretStr = Field(alias="DB_PASS")

    model_config = SettingsConfigDict(
        env_file="src/settings/.env.dev",
        env_file_encoding="utf-8",
        extra="ignore",
    )


class DBConfig(BaseSettings):
    host: str = Field(default="localhost", alias="DB_HOST")
    port: int = Field(default=5432, alias="DB_PORT")
    name: str = Field(alias="DB_NAME")
    use_logging: bool = Field(default=False, alias="DB_USE_LOGGING")
    pool_size: int = Field(default=5, alias="DB_POOL_SIZE")
    max_overflow: int = Field(default=5, alias="DB_MAX_OVERFLOW")

    def get_url(self, username: str, password: str) -> URL:
        return URL.create(
            drivername="postgresql+psycopg",
            username=username,
            password=password,
            host=self.host,
            port=self.port,
            database=self.name,
        )

    model_config = SettingsConfigDict(
        env_file="src/settings/.env",
        env_file_encoding="utf-8",
        extra="ignore",
    )


class Settings(BaseSettings):
    db_cfg: DBConfig = Field(default_factory=DBConfig)

    model_config = SettingsConfigDict(
        env_file="src/settings/.env",
        extra="ignore",
    )


settings = Settings()
