"""HuggingFace Inference API — text-to-image with deterministic brand seed."""
from __future__ import annotations
import hashlib
import io
import logging
import os

log = logging.getLogger(__name__)

PRIMARY_MODEL  = "black-forest-labs/FLUX.1-schnell"
FALLBACK_MODEL = "stabilityai/stable-diffusion-xl-base-1.0"


def brand_seed(brand_name: str) -> int:
    """MD5 of brand name → deterministic int seed. Same brand = same style every run."""
    return int(hashlib.md5(brand_name.encode()).hexdigest(), 16) % 2_147_483_647


def generate_image(prompt: str, seed: int, width: int = 1024, height: int = 1024) -> bytes | None:
    token = os.environ.get("HF_TOKEN", "")
    if not token:
        log.warning("HF_TOKEN not set — skipping image generation")
        return None

    try:
        from huggingface_hub import InferenceClient
        from PIL import Image
    except ImportError as e:
        log.error("Missing dependency: %s", e)
        return None

    client = InferenceClient(api_key=token)

    configs = [
        (PRIMARY_MODEL,  dict(width=width, height=height, num_inference_steps=4,  guidance_scale=0.0, seed=seed)),
        (FALLBACK_MODEL, dict(width=min(width, 1024), height=min(height, 1024), num_inference_steps=25, guidance_scale=7.5, seed=seed)),
    ]

    for model, kwargs in configs:
        try:
            img: Image.Image = client.text_to_image(prompt, model=model, **kwargs)
            buf = io.BytesIO()
            img.save(buf, format="PNG")
            data = buf.getvalue()
            log.info("Image via %s (%dx%d seed=%d) — %d bytes", model, width, height, seed, len(data))
            return data
        except Exception as exc:
            log.warning("HF %s failed: %s", model, exc)

    return None
