"""EXIF/metadata-based AI generator detection.

Looks for software tags, XMP/PNG text chunks, and known signatures left
behind by generators and editors. Never invents evidence: if nothing is
found, findings stay empty and ai_probability is None (detector abstains).
"""
from __future__ import annotations

from PIL import Image
from PIL.ExifTags import TAGS

from app.models.schemas import DetectorScore, MetadataFindings

# Signatures observed in Software/Make/Comment/XMP fields or PNG text chunks.
GENERATOR_SIGNATURES: dict[str, list[str]] = {
    "Midjourney": ["midjourney"],
    "DALL-E": ["dall-e", "dalle", "openai"],
    "Stable Diffusion": ["stable diffusion", "stablediffusion", "sd-webui", "automatic1111", "comfyui"],
    "Adobe Firefly": ["firefly"],
    "Google Imagen": ["imagen"],
    "Recraft": ["recraft"],
    "Leonardo AI": ["leonardo.ai", "leonardo ai"],
    "Playground AI": ["playground ai", "playground-v"],
    "DreamStudio": ["dreamstudio"],
    "Microsoft Designer": ["microsoft designer"],
    "Bing Image Creator": ["bing image creator"],
    "Gemini": ["gemini"],
    "ChatGPT Image Generation": ["chatgpt", "gpt-image"],
    "FLUX": ["flux.1", "black-forest-labs"],
    "Ideogram": ["ideogram"],
}

EDITING_SOFTWARE_SIGNATURES: dict[str, list[str]] = {
    "Adobe Photoshop": ["adobe photoshop", "photoshop"],
    "Adobe Lightroom": ["lightroom"],
    "GIMP": ["gimp"],
    "Affinity Photo": ["affinity photo"],
}


def _collect_text_fields(image: Image.Image) -> dict[str, str]:
    fields: dict[str, str] = {}

    exif = image.getexif()
    if exif:
        for tag_id, value in exif.items():
            tag_name = TAGS.get(tag_id, str(tag_id))
            try:
                fields[tag_name] = str(value)
            except Exception:
                continue

    # PNG text chunks (tEXt/iTXt) commonly hold "parameters"/"prompt"/"Software" for SD/ComfyUI exports.
    info = getattr(image, "text", None) or {}
    for key, value in info.items():
        fields[key] = str(value)

    for key in ("Software", "Comment", "Description", "Artist", "Copyright"):
        value = image.info.get(key)
        if value:
            fields[key] = str(value)

    return fields


def _match_signature(haystack: str, table: dict[str, list[str]]) -> str | None:
    lowered = haystack.lower()
    for name, needles in table.items():
        if any(needle in lowered for needle in needles):
            return name
    return None


def analyze_metadata(image: Image.Image) -> tuple[MetadataFindings, DetectorScore]:
    fields = _collect_text_fields(image)
    combined_text = " ".join(fields.values())

    generator = _match_signature(combined_text, GENERATOR_SIGNATURES)
    editing_software = _match_signature(combined_text, EDITING_SOFTWARE_SIGNATURES)
    software_tag = fields.get("Software")

    findings = MetadataFindings(
        has_exif=bool(fields),
        software_tag=software_tag,
        generator_detected=generator,
        editing_software_detected=editing_software,
        raw_tags=fields,
    )

    detector_findings: list[str] = []
    ai_probability: float | None = None

    if generator:
        ai_probability = 0.97
        detector_findings.append(f"Metadata contains a signature matching {generator}")
    elif editing_software and not fields:
        ai_probability = None
    elif editing_software:
        ai_probability = 0.4
        detector_findings.append(f"Metadata indicates editing with {editing_software}, no generator signature found")
    elif fields:
        # Camera EXIF present (make/model/exposure) suggests a real capture device.
        camera_indicators = {"Make", "Model", "ExposureTime", "FNumber", "ISOSpeedRatings", "FocalLength"}
        if camera_indicators.intersection(fields.keys()):
            ai_probability = 0.05
            detector_findings.append("Camera EXIF data (make/model/exposure) present, consistent with a real photograph")
        else:
            ai_probability = None
    else:
        ai_probability = None

    score = DetectorScore(
        name="metadata",
        weight=0.0,  # weight is applied by the fusion stage
        ai_probability=ai_probability,
        available=ai_probability is not None,
        findings=detector_findings,
    )
    return findings, score
