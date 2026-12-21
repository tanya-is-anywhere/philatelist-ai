from pathlib import Path

from pydantic_settings import BaseSettings, SettingsConfigDict

BASE_DIR = Path(__file__).resolve().parents[2]


class Settings(BaseSettings):
    # БД
    DB_USER: str = "philatelist_user"
    DB_PASSWORD: str = "password"
    DB_NAME: str = "philatelist_db"
    DB_HOST: str = "localhost"
    DB_PORT: str = "5432"

    # JWT
    JWT_SECRET: str = "super_secret"
    JWT_ALGORITHM: str = "HS256"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 30
    REFRESH_TOKEN_EXPIRE_DAYS: int = 7

    # hCaptcha
    HCAPTCHA_ENABLED: bool = False
    HCAPTCHA_SECRET_KEY: str = "0x0000000000000000000000000000000000000000"
    HCAPTCHA_VERIFY_URL: str = "https://api.hcaptcha.com/siteverify"
    HCAPTCHA_TIMEOUT_SECONDS: float = 5.0

    # CSRF (double-submit cookie)
    CSRF_COOKIE_NAME: str = "csrf_token"
    CSRF_HEADER_NAME: str = "X-CSRF-Token"
    CSRF_COOKIE_SECURE: bool = False

    # ИИ и загрузка файлов
    YOLO_WEIGHTS: str = ""
    # Explicit opt-in after migration + catalogue embeddings have been prepared.
    AI_CATALOG_ENABLED: bool = False
    AI_MIN_SIMILARITY: float = 0.8
    UPLOAD_DIR: str = str(BASE_DIR / "uploads")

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

    # Говорим Pydantic читать файл .env
    model_config = SettingsConfigDict(env_file=".env", extra="ignore")

settings = Settings()