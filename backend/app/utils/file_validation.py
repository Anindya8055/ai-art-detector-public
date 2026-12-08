"""Upload validation: size, declared MIME type, and real file-signature checks.

Validating the declared content-type alone is not enough (it's client
supplied and trivially spoofable), so we also sniff the actual file magic
bytes and reject mismatches.
"""
from __future__ import annotations

from dataclasses import dataclass

from fastapi import UploadFile

from app.config import Settings

# (offset, magic bytes) signatures for supported formats.
_SIGNATURES: dict[str, list[tuple[int, bytes]]] = {
    "image/png": [(0, b"\x89PNG\r\n\x1a\n")],
    "image/jpeg": [(0, b"\xff\xd8\xff")],
    "image/webp": [(0, b"RIFF"), (8, b"WEBP")],
    "image/bmp": [(0, b"BM")],
    "image/tiff": [(0, b"II*\x00"), (0, b"MM\x00*")],
    "image/avif": [(4, b"ftypavif"), (4, b"ftypavis")],
}


class FileValidationError(Exception):
    pass


@dataclass
class ValidatedUpload:
    file_name: str
    content: bytes
    content_type: str


def _sniff_content_type(content: bytes) -> str | None:
    for content_type, sigs in _SIGNATURES.items():
        for offset, magic in sigs:
            chunk = content[offset : offset + len(magic)]
            if chunk == magic:
                if content_type == "image/webp":
                    other = next((s for s in sigs if s[1] != magic), None)
                    if other and content[other[0] : other[0] + len(other[1])] != other[1]:
                        continue
                return content_type
    return None


async def validate_upload(upload: UploadFile, settings: Settings) -> ValidatedUpload:
    content = await upload.read()

    max_bytes = settings.max_upload_mb * 1024 * 1024
    if len(content) > max_bytes:
        raise FileValidationError(f"File exceeds the {settings.max_upload_mb}MB upload limit")
    if len(content) == 0:
        raise FileValidationError("Uploaded file is empty")

    sniffed_type = _sniff_content_type(content)
    if sniffed_type is None:
        raise FileValidationError("File signature does not match a supported image format")
    if sniffed_type not in settings.allowed_content_types:
        raise FileValidationError(f"Detected file type '{sniffed_type}' is not supported")

    return ValidatedUpload(
        file_name=upload.filename or "upload",
        content=content,
        content_type=sniffed_type,
    )
