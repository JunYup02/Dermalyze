"""업로드 이미지 검증(load_upload_image)에 대한 테스트."""
import asyncio
import io

import pytest
from fastapi import HTTPException, UploadFile
from PIL import Image

from app.services.image import load_upload_image


def make_image_bytes(image_format: str) -> bytes:
    buffer = io.BytesIO()
    Image.effect_noise((200, 200), 80).convert("RGB").save(buffer, image_format)
    return buffer.getvalue()


def load(data: bytes) -> Image.Image:
    return asyncio.run(load_upload_image(UploadFile(io.BytesIO(data))))


@pytest.mark.parametrize("image_format", ["JPEG", "PNG"])
def test_valid_image_is_loaded(image_format):
    assert load(make_image_bytes(image_format)).size == (200, 200)


@pytest.mark.parametrize("image_format", ["JPEG", "PNG"])
def test_truncated_image_returns_400(image_format):
    data = make_image_bytes(image_format)
    with pytest.raises(HTTPException) as exc_info:
        load(data[: len(data) // 2])
    assert exc_info.value.status_code == 400


def test_non_image_file_returns_400():
    with pytest.raises(HTTPException) as exc_info:
        load(b"not an image")
    assert exc_info.value.status_code == 400
