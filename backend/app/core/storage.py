import os
import uuid
from fastapi import UploadFile

from app.config import get_settings


def _cloudinary_configured() -> bool:
    settings = get_settings()
    return bool(
        settings.cloudinary_cloud_name
        and settings.cloudinary_api_key
        and settings.cloudinary_api_secret
    )


async def save_uploaded_image(file: UploadFile) -> str:
    settings = get_settings()
    content = await file.read()
    ext = os.path.splitext(file.filename or "image.jpg")[1] or ".jpg"

    if _cloudinary_configured():
        import cloudinary
        import cloudinary.uploader

        cloudinary.config(
            cloud_name=settings.cloudinary_cloud_name,
            api_key=settings.cloudinary_api_key,
            api_secret=settings.cloudinary_api_secret,
            secure=True,
        )
        result = cloudinary.uploader.upload(content, folder="saferent")
        return result["secure_url"]

    os.makedirs(settings.upload_dir, exist_ok=True)
    filename = f"{uuid.uuid4().hex}{ext}"
    file_path = os.path.join(settings.upload_dir, filename)
    with open(file_path, "wb") as f:
        f.write(content)
    return f"/uploads/{filename}"
