import os
from typing import Literal

from pydantic import BaseModel, SecretStr, model_validator
from pydantic_settings import BaseSettings, SettingsConfigDict


class EnvironmentSettings(BaseModel):
    STATE: Literal["dev", "test", "prod"] = "dev"
    DEBUG: bool = False


class AppSettings(BaseModel):
    VERSION: str = "0.1.0"
    PROJECT_NAME: str = "FintexAI"
    DESCRIPTION: str = "FintexAI is a platform to analyze financial data."
    HOST_PROTOCOL: str = "http"
    HOST: str = "localhost"
    PORT: int = 8000
    COOKIE_SECURE: bool = False
    ALLOWED_ORIGINS: list[str] = []
    ALLOWED_HOSTS: list[str] = []

    @property
    def HOST_URL(self) -> str:
        return f"{self.HOST_PROTOCOL}://{self.HOST}:{self.PORT}"


class PostgresSettings(BaseModel):
    HOST: str
    PORT: int = 5432
    USER: str
    PASSWORD: SecretStr
    DB_NAME: str

    @property
    def DB_URL(self) -> str:
        return f"postgresql+asyncpg://{self.USER}:{self.PASSWORD}@{self.HOST}:{self.PORT}/{self.DB_NAME}"


class RedisSettings(BaseModel):
    HOST: str = "localhost"
    PORT: int = 6379
    DB_INDEX: int = 0
    PASSWORD: SecretStr

    @property
    def URL(self) -> str:
        return f"redis://:{self.PASSWORD}@{self.HOST}:{self.PORT}/{self.DB_INDEX}"


class JWTSettings(BaseModel):
    SECRET_KEY: SecretStr
    ALGORITHM: Literal["HS256"] = "HS256"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 30
    REFRESH_TOKEN_EXPIRE_DAYS: int = 30
    ISSUER: str = "BudgetAI"
    AUDIENCE: str = "BudgetAI API"


class GmailSettings(BaseModel):
    USERNAME: str
    PASSWORD: SecretStr

    FROM: str
    FROM_NAME: str = "BudgetAI"

    SERVER: str = "smtp.gmail.com"
    PORT: int = 587

    STARTTLS: bool = True
    SSL_TLS: bool = False

    @model_validator(mode="after")
    def validate_tls_configuration(self) -> "GmailSettings":
        if self.STARTTLS and self.SSL_TLS:
            raise ValueError(
                "STARTTLS and SSL_TLS cannot both be enabled."
            )

        if not self.STARTTLS and not self.SSL_TLS:
            raise ValueError(
                "Either STARTTLS or SSL_TLS must be enabled."
            )

        return self



class FrontendSettings(BaseModel):
    HOST_PROTOCOL: str = "http"
    HOST: str = "localhost"
    PORT: int = 3000

    @property
    def URL(self) -> str:
        return f"{self.HOST_PROTOCOL}://{self.HOST}:{self.PORT}"


class LoggerSettings(BaseModel):
    LEVEL: Literal["DEBUG", "INFO", "WARNING", "ERROR", "CRITICAL"] | None = None

    TO_FILE: bool = False
    LOG_DIR: str = "logs"

    MAX_BYTES: int = 5 * 1024 * 1024
    BACKUP_COUNT: int = 4

class TaskiqSettings(BaseModel):
    TASKS_REDIS_DB: int = 3

class Settings(BaseSettings):
    env: EnvironmentSettings
    app: AppSettings
    postgres: PostgresSettings
    redis: RedisSettings
    jwt: JWTSettings
    gmail: GmailSettings
    frontend: FrontendSettings
    logger: LoggerSettings
    taskiq: TaskiqSettings
    
    model_config = SettingsConfigDict(
        env_file=f".env.{os.getenv('ENV_STATE', 'dev')}",
        env_file_encoding="utf-8",
        env_nested_delimiter="__",
        extra="ignore",
    )


settings = Settings()  # type: ignore[call-arg]
