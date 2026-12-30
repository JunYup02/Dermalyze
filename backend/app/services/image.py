import io

from fastapi import HTTPException, UploadFile
from PIL import Image

MAX_UPLOAD_BYTES = 10 * 1024 * 1024


async def load_upload_image(file: UploadFile) -> Image.Image:
    data = await file.read()
    if len(data) > MAX_UPLOAD_BYTES:
        raise HTTPException(status_code=400, detail="The image file is too large (10MB max).")
    try:
        image = Image.open(io.BytesIO(data))
        # open() only reads the header -- load() decodes the pixels, so a truncated or
        # corrupted photo is rejected here instead of crashing later in classification.
        image.load()
        return image
    except (OSError, SyntaxError, Image.DecompressionBombError):
        raise HTTPException(status_code=400, detail="Could not open the image file. Please try a different file.")
