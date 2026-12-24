from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from sqlalchemy import text

from app.api.v1 import auth, collection, recognize, stamps, users
from app.core.config import settings
from app.core.csrf import CSRFMiddleware
from app.core.exceptions import register_exception_handlers
from app.db.session import engine
from app.utils.logger import setup_logging

setup_logging()

app = FastAPI(
    title="PhilatelistAI API",
    description="API для распознавания и оценки почтовых марок",
    version="1.0.0",
)

register_exception_handlers(app)

# Middleware order: the last one added runs first. CSRF is inner, CORS is outer,
# so CSRF rejections still receive CORS headers for the SPA.
app.add_middleware(CSRFMiddleware)
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.CORS_ORIGINS_LIST,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Public endpoints: /register, /login, /refresh, /csrf
app.include_router(auth.router)
app.include_router(auth.router, prefix="/api/v1/auth", include_in_schema=False)

# Profile and catalogue endpoints.
app.include_router(users.router)
app.include_router(users.router, prefix="/api/v1", include_in_schema=False)
app.include_router(stamps.router)
app.include_router(stamps.router, prefix="/api/v1", include_in_schema=False)

# Recognition and collection endpoints.
app.include_router(recognize.router)
app.include_router(recognize.router, prefix="/api/v1", include_in_schema=False)
app.include_router(collection.router)
app.include_router(collection.router, prefix="/api/v1", include_in_schema=False)

# Решение по /uploads (План №17, задача 17): для MVP статика остаётся публичной,
# так как имена файлов — случайные UUID, а фронт использует <img src="/uploads/...">
# для рамок распознавания. Закрытие через Authorization сломало бы <img>; при
# переходе в продакшн использовать подписанные URL или прокси-эндпоинт.
settings.UPLOAD_PATH.mkdir(parents=True, exist_ok=True)
app.mount("/uploads", StaticFiles(directory=settings.UPLOAD_PATH), name="uploads")


@app.get("/health")
def health_check():
    # Проверяем подключение к БД, выполняя простой запрос
    db_status = "disconnected"
    try:
        with engine.connect() as connection:
            connection.execute(text("SELECT 1"))
            db_status = "connected"
    except Exception as e:
        db_status = f"error: {str(e)}"

    return {
        "status": "ok",
        "message": "Сервер PhilatelistAI работает!",
        "database": db_status,
    }
