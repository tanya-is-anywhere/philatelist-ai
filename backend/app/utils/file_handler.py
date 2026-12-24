"""Helpers for validating and storing uploaded images."""

from __future__ import annotations

import uuid
from pathlib import Path

import aiofiles
from fastapi import UploadFile
from PIL import Image

from app.core.config import settings

ALLOWED_SUFFIXES = {".jpg", ".jpeg", ".png", ".webp"}
_READ_CHUNK = 1024 * 1024


async def save_upload_image(file: UploadFile) -> Path:
    """Validate size/type/image integrity, save into ``uploads/`` and return its path."""
    suffix = Path(file.filename or "").suffix.lower()
    if suffix not in ALLOWED_SUFFIXES:
        raise ValueError("Unsupported image format. Use JPG, PNG or WEBP.")

    content_type = (file.content_type or "").split(";", 1)[0].strip().lower()
    if content_type and content_type not in settings.ALLOWED_UPLOAD_CONTENT_TYPES_SET:
        raise ValueError("Unsupported content type. Use JPG, PNG or WEBP.")

    max_bytes = settings.MAX_UPLOAD_SIZE_BYTES
    upload_dir = settings.UPLOAD_PATH
    upload_dir.mkdir(parents=True, exist_ok=True)
    path = upload_dir / f"{uuid.uuid4()}{suffix}"

    written = 0
    try:
        async with aiofiles.open(path, "wb") as output:
            while chunk := await file.read(_READ_CHUNK):
                written += len(chunk)
                if written > max_bytes:
                    raise ValueError(
                        f"File is too large. Maximum size is {settings.MAX_UPLOAD_SIZE_MB} MB."
                    )
                await output.write(chunk)

        try:
            with Image.open(path) as image:
                image.verify()
        except Exception as exc:
            raise ValueError("Uploaded file is not a valid image.") from exc
    except Exception:
        path.unlink(missing_ok=True)
        raise

    return path
