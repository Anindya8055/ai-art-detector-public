from functools import lru_cache
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    app_name: str = "AI Art Detector"
    environment: str = "development"
    # Next dev auto-falls back to the next free port when 3000 is taken by
    # another local project, so a handful of likely ports are allow-listed
    # here to avoid CORS breakage every time that happens.
    cors_origins: list[str] = [
        f"http://{host}:{port}"
        for host in ("localhost", "127.0.0.1")
        for port in range(3000, 3010)
    ]

    max_upload_mb: int = 25
    allowed_content_types: list[str] = [
        "image/png",
        "image/jpeg",
        "image/webp",
        "image/bmp",
        "image/tiff",
        "image/avif",
    ]
    upload_dir: str = "uploads"
    history_dir: str = "uploads/history"
    history_db_path: str = "uploads/history.db"
    max_batch_files: int = 100

    vision_model_enabled: bool = True
    # Chosen by measurement, not reputation - see benchmark/optimize_ensemble.py.
    # This is the best-scoring combination found across six training attempts
    # (v1/v3/v4/v5/v6) and every off-the-shelf model tried:
    #   86.7% correct (13/15), 71% AI recall, 100% human precision, 0 false AI
    #   flags on real artwork - beats the previous best (v4-based, 80%) outright.
    #
    # ai-detector-v6 is our own SwinV2 fine-tuned on Defactify (5 MODERN diffusion
    # generators: SD2.1, SDXL, SD3, DALL-E 3, Midjourney v6 - deliberately NO
    # legacy GANs) + AI-ArtBench human paintings, with anti-shortcut augmentation.
    # It is the first of our own models to catch photorealistic modern-diffusion
    # output with high confidence (Midjourney astronaut/skeleton/food images:
    # 0.96-0.98) rather than missing it entirely. It still misses painterly/
    # stylised Midjourney output and has one known false positive on a real photo
    # (Golden Gate Bridge, 0.976) - averaging with the other two members corrects
    # that in the ensemble. Solo it scores only 66.7%; do NOT use it alone.
    #
    # Training history, for whoever touches this next:
    #   v1 (ArtBench only)              26.7% - learned a 256px resolution fingerprint
    #   v3 (+ anti-shortcut aug)         40%   - fixed the fingerprint, but SD/LD-only
    #   v4 (GenImage 7-gen + ArtBench)   73% solo, 80% ensemble - missed Midjourney
    #   v5 (ArtiFact 25-gen + ArtBench)  66.7% - 20/25 were legacy GANs; learned
    #                                            "GAN artifact = fake", didn't
    #                                            transfer to diffusion; missed
    #                                            EVERY Midjourney test image
    #   v6 (Defactify 5 modern gens)     66.7% solo, 86.7% ensemble - THIS ONE
    #
    # haywoodsloan on its own flags Van Gogh 96.6% / Hokusai 98.9% "AI" (photo-
    # tuned); averaging with the others cancels those false positives. Member only.
    #
    # NOTE: the v6 path is absolute for this machine. On another host, update it
    # (or drop it - the remaining two still form a valid 80% ensemble).
    vision_model_ids: list[str] = [
        "E:/AI Art Detector/backend/models/ai-detector-v6",
        "Organika/sdxl-detector",
        "haywoodsloan/ai-image-detector-deploy",
    ]
    clip_model_id: str = "openai/clip-vit-base-patch32"

    fusion_weight_metadata: float = 0.15
    fusion_weight_frequency: float = 0.20
    fusion_weight_vision: float = 0.50
    fusion_weight_texture: float = 0.15

    rate_limit_per_minute: int = 30

    model_config = SettingsConfigDict(env_file=".env", env_prefix="AAD_")


@lru_cache
def get_settings() -> Settings:
    return Settings()
