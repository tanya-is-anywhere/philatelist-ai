from __future__ import annotations

import logging
from pathlib import Path

from pydantic import model_validator
from pydantic_settings import BaseSettings, SettingsConfigDict

BASE_DIR = Path(__file__).resolve().parents[2]
logger = logging.getLogger(__name__)

DEFAULT_DB_PASSWORD = "password"
DEFAULT_JWT_SECRET = "super_secret"


class Settings(BaseSettings):
    # БД
    DB_USER: str = "philatelist_user"
    DB_PASSWORD: str = DEFAULT_DB_PASSWORD
    DB_NAME: str = "philatelist_db"
    DB_HOST: str = "localhost"
    DB_PORT: str = "5432"

    # JWT
    JWT_SECRET: str = DEFAULT_JWT_SECRET
    JWT_ALGORITHM: str = "HS256"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 30
    REFRESH_TOKEN_EXPIRE_DAYS: int = 7
    PASSWORD_RESET_TOKEN_EXPIRE_MINUTES: int = 30
    # В MVP без SMTP токен сброса возвращается в ответе для тестирования сценария.
    # В продакшене задайте SMTP_HOST и отключите PasswordResetResponse.reset_token.
    PASSWORD_RESET_RETURN_TOKEN: bool = True
    PASSWORD_RESET_SUBJECT: str = "Восстановление пароля PhilatelistAI"
    FRONTEND_URL: str = "http://localhost:5173"

    # SMTP (опционально: если не задан, письмо не отправляется)
    SMTP_HOST: str = ""
    SMTP_PORT: int = 587
    SMTP_USER: str = ""
    SMTP_PASSWORD: str = ""
    SMTP_FROM: str = "no-reply@philatelist.ai"
    SMTP_USE_TLS: bool = True

    # hCaptcha
    HCAPTCHA_ENABLED: bool = False
    HCAPTCHA_SECRET_KEY: str = "0x0000000000000000000000000000000000000000"
    HCAPTCHA_VERIFY_URL: str = "https://api.hcaptcha.com/siteverify"
    HCAPTCHA_TIMEOUT_SECONDS: float = 5.0

    # CSRF (double-submit cookie)
    CSRF_COOKIE_NAME: str = "csrf_token"
    CSRF_HEADER_NAME: str = "X-CSRF-Token"
    CSRF_COOKIE_SECURE: bool = False

    # CORS: список origins через запятую (например, "http://localhost:5173,http://127.0.0.1:5173")
    CORS_ORIGINS: str = "http://localhost:5173,http://127.0.0.1:5173"

    # Rate limiting (in-memory, на процесс)
    RATE_LIMIT_ENABLED: bool = True
    RATE_LIMIT_WINDOW_SECONDS: int = 60
    RATE_LIMIT_LOGIN: int = 30
    RATE_LIMIT_REGISTER: int = 20
    RATE_LIMIT_RECOGNIZE: int = 20
    RATE_LIMIT_PASSWORD_RESET: int = 10

    # ИИ и загрузка файлов
    YOLO_WEIGHTS: str = ""
    # Explicit opt-in after migration + catalogue embeddings have been prepared.
    AI_CATALOG_ENABLED: bool = False
    AI_MIN_SIMILARITY: float = 0.8
    UPLOAD_DIR: str = str(BASE_DIR / "uploads")
    MAX_UPLOAD_SIZE_MB: int = 10
    ALLOWED_UPLOAD_CONTENT_TYPES: str = "image/jpeg,image/png,image/webp"

    # Если true, запуск с дефолтными секретами запрещён (для продакшена).
    REQUIRE_SECURE_SECRETS: bool = False

    @model_validator(mode="after")
    def check_default_secrets(self) -> Settings:
        defaults = [
            name
            for name, value in (
                ("DB_PASSWORD", self.DB_PASSWORD),
                ("JWT_SECRET", self.JWT_SECRET),
            )
            if value in (DEFAULT_DB_PASSWORD, DEFAULT_JWT_SECRET)
        ]
        if defaults:
            message = (
                "Используются значения по умолчанию для %s. "
                "Задайте их в .env / переменных окружения." % ", ".join(defaults)
            )
            if self.REQUIRE_SECURE_SECRETS:
                raise ValueError(message)
            logger.warning(message)
        return self

    # Автоматически собираем URL для подключения к БД
    @property
    def DATABASE_URL(self) -> str:
        return f"postgresql://{self.DB_USER}:{self.DB_PASSWORD}@{self.DB_HOST}:{self.DB_PORT}/{self.DB_NAME}"

    @property
    def BASE_DIR(self) -> Path:
        return BASE_DIR

    @property
    def UPLOAD_PATH(self) -> Path:
        path = Path(self.UPLOAD_DIR)
        return path if path.is_absolute() else BASE_DIR / path

    @property
    def CORS_ORIGINS_LIST(self) -> list[str]:
        return [origin.strip() for origin in self.CORS_ORIGINS.split(",") if origin.strip()]

    @property
    def MAX_UPLOAD_SIZE_BYTES(self) -> int:
        return self.MAX_UPLOAD_SIZE_MB * 1024 * 1024

    @property
    def ALLOWED_UPLOAD_CONTENT_TYPES_SET(self) -> set[str]:
        return {
            content_type.strip().lower()
            for content_type in self.ALLOWED_UPLOAD_CONTENT_TYPES.split(",")
            if content_type.strip()
        }

    # Говорим Pydantic читать файл .env
    model_config = SettingsConfigDict(env_file=".env", extra="ignore")


settings = Settings()
