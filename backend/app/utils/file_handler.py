"""Helpers for storing uploaded images."""

from __future__ import annotations

import uuid
from pathlib import Path

import aiofiles
from fastapi import UploadFile
from PIL import Image

from app.core.config import settings

ALLOWED_SUFFIXES = {".jpg", ".jpeg", ".png", ".webp"}


async def save_upload_image(file: UploadFile) -> Path:
    """Save an uploaded image into ``uploads/`` and return its path."""
    suffix = Path(file.filename or "").suffix.lower()
    if suffix not in ALLOWED_SUFFIXES:
        raise ValueError("Unsupported image format. Use JPG, PNG or WEBP.")

    upload_dir = settings.UPLOAD_PATH
    upload_dir.mkdir(parents=True, exist_ok=True)
    path = upload_dir / f"{uuid.uuid4()}{suffix}"

    async with aiofiles.open(path, "wb") as output:
        while chunk := await file.read(1024 * 1024):
            await output.write(chunk)

    try:
        with Image.open(path) as image:
            image.verify()
    except Exception:
        path.unlink(missing_ok=True)
        raise ValueError("Uploaded file is not a valid image.")

    return path
