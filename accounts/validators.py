import os
from django.core.exceptions import ValidationError

ALLOWED_EXT = {".jpg", ".jpeg", ".png", ".webp"}
MAX_BYTES = 2 * 1024 * 1024  # 2 MB


def validate_avatar(f):
    ext = os.path.splitext(f.name)[1].lower()
    if ext not in ALLOWED_EXT:
        raise ValidationError("Unsupported file type. Upload a JPG, PNG or WEBP image.")
    if f.size > MAX_BYTES:
        raise ValidationError("Image is too large. Maximum size is 2 MB.")
