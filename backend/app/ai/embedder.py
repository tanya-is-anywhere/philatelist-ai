"""DINOv2-small embeddings (384 dimensions), loaded lazily once per process."""

from __future__ import annotations

from functools import lru_cache
from threading import RLock

from PIL import Image, ImageOps

EMBEDDING_DIM = 384
MODEL_ID = "facebook/dinov2-small"
_lock = RLock()


@lru_cache(maxsize=1)
def _load_model():
    # Optional ML dependencies must not prevent the regular API from starting.
    from transformers import AutoImageProcessor, AutoModel

    processor = AutoImageProcessor.from_pretrained(MODEL_ID, use_fast=False)
    model = AutoModel.from_pretrained(MODEL_ID, use_safetensors=True).to("cpu").eval()
    return processor, model


def get_embedding(image_path: str | Image.Image) -> list[float]:
    """Return a unit-normalized CLS vector; accepts a file path or in-memory crop."""
    import torch

    with _lock:
        processor, model = _load_model()
        if isinstance(image_path, Image.Image):
            image = ImageOps.exif_transpose(image_path).convert("RGB")
        else:
            with Image.open(image_path) as source:
                image = ImageOps.exif_transpose(source).convert("RGB")
        inputs = processor(images=image, return_tensors="pt")
        with torch.inference_mode():
            vector = model(**inputs).last_hidden_state[:, 0, :]
            vector = torch.nn.functional.normalize(vector, dim=-1)[0].cpu()
        if (
            vector.numel() != EMBEDDING_DIM
            or not torch.isfinite(vector).all()
            or vector.norm() == 0
        ):
            raise ValueError("DINOv2 returned an invalid embedding")
        return vector.tolist()
