from __future__ import annotations

from fastapi import APIRouter, File, HTTPException, UploadFile, status

from app.db.schemas import RecognizeResponse
from app.services.ai_service import process_image
from app.utils.file_handler import save_upload_image

router = APIRouter(prefix="/recognize", tags=["recognize"])


@router.post("", response_model=RecognizeResponse)
async def recognize_image(file: UploadFile = File(...)) -> RecognizeResponse:
    """Accept a photo, run the AI detector and return bounding boxes."""
    try:
        path = await save_upload_image(file)
    except ValueError as exc:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(exc),
        )

    stamps = await process_image(str(path))

    if not stamps:
        return RecognizeResponse(
            stamps=[],
            message="Марки не найдены. Попробуйте загрузить более чёткое фото.",
            image_url=f"/uploads/{path.name}",
        )

    return RecognizeResponse(stamps=stamps, image_url=f"/uploads/{path.name}")
