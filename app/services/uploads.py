from uuid import uuid4

from fastapi import HTTPException, UploadFile

from app.core.config import (
    ALLOWED_IMAGE_TYPES,
    FOOD_UPLOADS_DIR,
    MAX_IMAGE_SIZE_BYTES,
)


async def save_food_image(file: UploadFile) -> str:
    content_type = (file.content_type or "").lower()
    extension = ALLOWED_IMAGE_TYPES.get(content_type)
    if extension is None:
        raise HTTPException(
            status_code=400,
            detail="Only JPG, PNG, WEBP or GIF images are allowed",
        )

    content = await file.read(MAX_IMAGE_SIZE_BYTES + 1)
    if not content:
        raise HTTPException(status_code=400, detail="Image file is empty")

    if len(content) > MAX_IMAGE_SIZE_BYTES:
        raise HTTPException(status_code=400, detail="Image must be under 5MB")

    filename = f"{uuid4().hex}{extension}"
    target_path = FOOD_UPLOADS_DIR / filename
    target_path.write_bytes(content)

    return f"/uploads/foods/{filename}"
