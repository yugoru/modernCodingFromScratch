"""Настройки приложения — только из переменных окружения.

Почему не из файла с настройками в коде: одно и то же приложение должно работать на вашем
компьютере, на стенде и на проде с разными паролями и адресами. Если настройки лежат в коде,
их приходится править перед каждой выкладкой — и рано или поздно пароль от прода уезжает в репозиторий.
"""

from __future__ import annotations

from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", extra="ignore")

    postgres_user: str = "booking"
    postgres_password: str = "booking_local_password"
    postgres_db: str = "booking"
    postgres_host: str = "db"
    postgres_port: int = 5432

    app_env: str = "local"

    @property
    def database_url(self) -> str:
        return (
            f"postgresql://{self.postgres_user}:{self.postgres_password}"
            f"@{self.postgres_host}:{self.postgres_port}/{self.postgres_db}"
        )

    @property
    def is_production(self) -> bool:
        return self.app_env == "production"


settings = Settings()
